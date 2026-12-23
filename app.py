"""
商圏エリア分析ダッシュボード
愛知県11市（西三河8市・知多3市）の人口・住宅着工・人口移動・ストック・補助金データを
可視化する不動産・住宅マーケティング向け社内分析プラットフォーム
"""

import importlib.util
import math
import os
from datetime import datetime, timezone, timedelta

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ============================================================
# 定数・カラーパレット（洗練されたコーポレート・スレート系）
# ============================================================

APP_VERSION = "2.0"
JST = timezone(timedelta(hours=9))
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
SCRIPTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scripts")
GITHUB_ACTIONS_URL = "https://github.com/togashii-lgtm/area-dashboard/actions/workflows/monthly_update.yml"

CITIES = {
    "23202": {"name": "岡崎市", "area": "西三河", "lat": 34.9554, "lon": 137.1729},
    "23209": {"name": "碧南市", "area": "西三河", "lat": 34.8845, "lon": 136.9953},
    "23210": {"name": "刈谷市", "area": "西三河", "lat": 34.9892, "lon": 136.9984},
    "23211": {"name": "豊田市", "area": "西三河", "lat": 35.0831, "lon": 137.1558},
    "23212": {"name": "安城市", "area": "西三河", "lat": 34.9599, "lon": 137.0805},
    "23213": {"name": "西尾市", "area": "西三河", "lat": 34.8637, "lon": 137.0583},
    "23222": {"name": "東海市", "area": "知多",   "lat": 35.0253, "lon": 136.9066},
    "23223": {"name": "大府市", "area": "知多",   "lat": 35.0084, "lon": 136.9609},
    "23224": {"name": "知多市", "area": "知多",   "lat": 34.9951, "lon": 136.8653},
    "23225": {"name": "知立市", "area": "西三河", "lat": 35.0069, "lon": 137.0401},
    "23227": {"name": "高浜市", "area": "西三河", "lat": 34.9272, "lon": 136.9896},
}

CITY_NAMES = {v["name"]: k for k, v in CITIES.items()}

# 視認性と統一感を両立したコーポレート・チャートパレット
CITY_COLORS = {
    "岡崎市": "#1E3A5F",  # Deep Navy
    "刈谷市": "#2563EB",  # Royal Blue
    "安城市": "#0D9488",  # Slate Teal
    "豊田市": "#334155",  # Dark Slate
    "西尾市": "#0284C7",  # Steel Sky
    "東海市": "#4F46E5",  # Muted Indigo
    "大府市": "#0891B2",  # Cyan Slate
    "知多市": "#6366F1",  # Soft Indigo
    "知立市": "#14B8A6",  # Muted Teal
    "碧南市": "#64748B",  # Cool Gray
    "高浜市": "#94A3B8",  # Silver Slate
}

MIGRATION_GEO_COORDS = {
    # 対象11市
    "岡崎市": (34.9554, 137.1729),
    "碧南市": (34.8845, 136.9953),
    "刈谷市": (34.9892, 136.9984),
    "豊田市": (35.0831, 137.1558),
    "安城市": (34.9599, 137.0805),
    "西尾市": (34.8637, 137.0583),
    "東海市": (35.0253, 136.9066),
    "大府市": (35.0084, 136.9609),
    "知多市": (34.9951, 136.8653),
    "知立市": (35.0069, 137.0401),
    "高浜市": (34.9272, 136.9896),
    # 名古屋市および各区
    "名古屋市": (35.1815, 136.9064),
    "名古屋市 緑区": (35.0862, 136.9658),
    "名古屋市 南区": (35.0975, 136.9328),
    "名古屋市 中区": (35.1709, 136.9077),
    "名古屋市 天白区": (35.1294, 136.9856),
    "名古屋市 名東区": (35.1742, 137.0089),
    "名古屋市 熱田区": (35.1272, 136.9084),
    "名古屋市 港区": (35.1086, 136.8833),
    "名古屋市 瑞穂区": (35.1325, 136.9347),
    "名古屋市 昭和区": (35.1481, 136.9367),
    "名古屋市 千種区": (35.1664, 136.9500),
    "名古屋市 東区": (35.1800, 136.9333),
    "名古屋市 中村区": (35.1706, 136.8647),
    "名古屋市 西区": (35.1950, 136.8850),
    "名古屋市 北区": (35.2150, 136.9150),
    "名古屋市 守山区": (35.2000, 136.9833),
    "名古屋市 中川区": (35.1389, 136.8600),
    # 近隣市町村
    "みよし市": (35.0772, 137.0789),
    "半田市": (34.8919, 136.9328),
    "豊明市": (35.0531, 137.0142),
    "日進市": (35.1311, 137.0433),
    "東郷町": (35.0878, 137.0431),
    "東浦町": (34.9753, 136.9697),
    "阿久比町": (34.9317, 136.9189),
    "武豊町": (34.8519, 136.9197),
    "常滑市": (34.8872, 136.8378),
    "幸田町": (34.8631, 137.1644),
    "蒲郡市": (34.8275, 137.2217),
    "豊川市": (34.8256, 137.3934),
    "豊橋市": (34.7692, 137.3914),
    "新城市": (34.9031, 137.4961),
    "田原市": (34.6681, 137.2661),
    "長久手市": (35.1833, 137.0500),
    "瀬戸市": (35.2231, 137.0847),
    "春日井市": (35.2472, 136.9728),
    "小牧市": (35.2900, 136.9100),
    "一宮市": (35.3083, 136.8000),
    "津島市": (35.1767, 136.7267),
    "愛西市": (35.1500, 136.7333),
    "弥富市": (35.1139, 136.7236),
    "あま市": (35.1917, 136.7972),
    "清須市": (35.2000, 136.8500),
    "北名古屋市": (35.2417, 136.8722),
    # 広域主要地域
    "東京都特別区部": (35.6895, 139.6917),
    "浜松市": (34.7108, 137.7261),
    "四日市市": (34.9653, 136.6247),
    "桑名市": (35.0644, 136.6833),
    "鈴鹿市": (34.8822, 136.5839),
    "岐阜市": (35.4233, 136.7606),
    # 都道府県代表点
    "愛知県": (35.1802, 136.9066),
    "岐阜県": (35.3912, 136.7223),
    "三重県": (34.7303, 136.5086),
    "静岡県": (34.9756, 138.3828),
    "東京都": (35.6895, 139.6917),
    "神奈川県": (35.4478, 139.6425),
    "大阪府": (34.6863, 135.5200),
    "兵庫県": (34.6913, 135.1830),
    "埼玉県": (35.8574, 139.6489),
    "千葉県": (35.6051, 140.1233),
    "長野県": (36.6513, 138.1810),
    "京都府": (35.0211, 135.7556),
    "福岡県": (33.6064, 130.4183),
    "北海道": (43.0642, 141.3469),
}

NAGOYA_WARD_CODES = {f"231{i:02d}" for i in range(1, 17)}
TOKYO_WARD_CODES = {f"131{i:02d}" for i in range(1, 24)}

# ============================================================
# ページ設定 & デザインシステム CSS
# ============================================================

st.set_page_config(
    page_title="商圏エリア分析 | 愛知県11市 市場データ",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Noto+Sans+JP:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', 'Noto Sans JP', 'Hiragino Sans', 'Yu Gothic UI', 'Meiryo', sans-serif;
        color: #0F172A;
    }

    /* メインキャンバス */
    .stApp {
        background-color: #F8FAFC;
    }
    .block-container {
        padding-top: 2.0rem !important;
        padding-bottom: 3rem !important;
        max-width: 1380px;
    }

    /* サイドバー */
    section[data-testid="stSidebar"] {
        background-color: #F1F5F9;
        border-right: 1px solid #E2E8F0;
    }
    section[data-testid="stSidebar"] .block-container {
        padding-top: 1.5rem !important;
        padding-left: 1.1rem !important;
        padding-right: 1.1rem !important;
    }
    .sb-brand {
        padding: 4px 0 12px 0;
        border-bottom: 1px solid #CBD5E1;
        margin-bottom: 14px;
    }
    .sb-brand-eyebrow {
        font-size: 0.65rem;
        font-weight: 700;
        letter-spacing: 0.12em;
        color: #475569;
        text-transform: uppercase;
        margin-bottom: 2px;
    }
    .sb-brand-title {
        font-size: 1.15rem;
        font-weight: 700;
        color: #0F172A;
        letter-spacing: -0.01em;
        white-space: nowrap;
        line-height: 1.3;
    }
    .sb-section-label {
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.06em;
        color: #475569;
        text-transform: uppercase;
        margin: 14px 0 6px 0;
    }
    .sb-status-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 10px 12px;
        margin-bottom: 10px;
        font-size: 0.76rem;
        color: #334155;
        line-height: 1.55;
    }
    .sb-status-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 6px;
    }
    .sb-status-dot {
        display: inline-block;
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background-color: #10B981;
        margin-right: 5px;
    }

    /* Multiselect タグの色を洗練された濃紺へ統一 */
    [data-baseweb="tag"] {
        background-color: #1E3A5F !important;
        border-radius: 5px !important;
        font-size: 0.78rem !important;
    }
    [data-baseweb="tag"] span {
        color: #FFFFFF !important;
    }

    /* ボタンの統一スタイル */
    div.stButton > button {
        border-radius: 6px !important;
        font-size: 0.82rem !important;
        font-weight: 600 !important;
        border: 1px solid #CBD5E1 !important;
        background-color: #FFFFFF !important;
        color: #1E293B !important;
        padding: 0.38rem 0.75rem !important;
        transition: all 0.15s ease;
    }
    div.stButton > button:hover {
        border-color: #1E3A5F !important;
        color: #1E3A5F !important;
        background-color: #F8FAFC !important;
    }
    div.stButton > button[kind="primary"] {
        background-color: #1E3A5F !important;
        color: #FFFFFF !important;
        border-color: #1E3A5F !important;
    }
    div.stButton > button[kind="primary"]:hover {
        background-color: #152B47 !important;
        border-color: #152B47 !important;
        color: #FFFFFF !important;
    }

    /* アプリトップヘッダー */
    .app-header {
        display: flex;
        justify-content: space-between;
        align-items: flex-end;
        flex-wrap: wrap;
        gap: 12px;
        padding-bottom: 14px;
        border-bottom: 1px solid #E2E8F0;
        margin-bottom: 14px;
    }
    .app-eyebrow {
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.1em;
        color: #2563EB;
        text-transform: uppercase;
        margin-bottom: 4px;
    }
    .app-title {
        font-size: 1.65rem;
        font-weight: 700;
        color: #0F172A;
        letter-spacing: -0.02em;
        line-height: 1.2;
        margin: 0;
    }
    .app-meta-pill {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 999px;
        padding: 5px 12px;
        font-size: 0.76rem;
        font-weight: 500;
        color: #475569;
    }
    .app-scope-line {
        font-size: 0.82rem;
        color: #64748B;
        margin-top: 6px;
    }

    /* タブナビゲーション（ミニマル・アンダーライン） */
    div[data-baseweb="tab-list"] {
        gap: 6px;
        border-bottom: 1px solid #E2E8F0;
        margin-bottom: 18px;
    }
    button[data-baseweb="tab"] {
        padding: 8px 14px !important;
        font-size: 0.86rem !important;
        font-weight: 600 !important;
        color: #64748B !important;
        background: transparent !important;
        border-radius: 6px 6px 0 0 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #1E3A5F !important;
    }
    div[data-baseweb="tab-highlight"] {
        background-color: #1E3A5F !important;
        height: 2px !important;
    }

    /* セクション見出し */
    .section-head {
        font-size: 1.05rem;
        font-weight: 700;
        color: #0F172A;
        letter-spacing: -0.01em;
        margin: 18px 0 4px 0;
        padding-bottom: 6px;
        border-bottom: 1px solid #E2E8F0;
    }
    .section-sub {
        font-size: 0.8rem;
        color: #64748B;
        margin: 2px 0 12px 0;
    }

    /* KPI カード */
    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 16px 18px;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
        height: 100%;
    }
    .kpi-label {
        font-size: 0.74rem;
        font-weight: 600;
        color: #64748B;
        letter-spacing: 0.02em;
        margin-bottom: 8px;
    }
    .kpi-value {
        font-size: 1.65rem;
        font-weight: 700;
        color: #0F172A;
        font-variant-numeric: tabular-nums;
        letter-spacing: -0.02em;
        line-height: 1.15;
    }
    .kpi-unit {
        font-size: 0.88rem;
        font-weight: 500;
        color: #475569;
        margin-left: 3px;
    }
    .kpi-footer {
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 6px;
        margin-top: 8px;
        font-size: 0.74rem;
        color: #64748B;
    }
    .delta-pos {
        display: inline-block;
        background: #ECFDF5;
        color: #047857;
        border: 1px solid #A7F3D0;
        border-radius: 4px;
        padding: 1px 6px;
        font-weight: 600;
        font-variant-numeric: tabular-nums;
    }
    .delta-neg {
        display: inline-block;
        background: #FEF2F2;
        color: #B91C1C;
        border: 1px solid #FECACA;
        border-radius: 4px;
        padding: 1px 6px;
        font-weight: 600;
        font-variant-numeric: tabular-nums;
    }
    .delta-neu {
        display: inline-block;
        background: #F1F5F9;
        color: #475569;
        border: 1px solid #E2E8F0;
        border-radius: 4px;
        padding: 1px 6px;
        font-weight: 600;
    }

    /* チャート・テーブル外枠 */
    .chart-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 14px 16px 8px 16px;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
        margin-bottom: 12px;
    }

    /* 解説ボックス */
    .guide-grid {
        background: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 12px 16px;
        font-size: 0.84rem;
        line-height: 1.65;
        color: #334155;
    }
    .guide-row {
        margin-bottom: 6px;
    }
    .guide-row:last-child {
        margin-bottom: 0;
    }
    .guide-key {
        display: inline-block;
        min-width: 96px;
        font-weight: 700;
        color: #1E3A5F;
    }

    /* 注意バナー */
    .notice-bar {
        background: #FFFBEB;
        border: 1px solid #FDE68A;
        border-left: 3px solid #D97706;
        border-radius: 6px;
        padding: 10px 14px;
        font-size: 0.82rem;
        color: #78350F;
        line-height: 1.6;
        margin-bottom: 14px;
    }
    .info-bar {
        background: #F1F5F9;
        border: 1px solid #E2E8F0;
        border-left: 3px solid #1E3A5F;
        border-radius: 6px;
        padding: 10px 14px;
        font-size: 0.82rem;
        color: #334155;
        line-height: 1.6;
        margin-bottom: 14px;
    }

    /* 補助金カード */
    .sub-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 16px 20px;
        margin-bottom: 12px;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
    }
    .sub-badge {
        display: inline-block;
        padding: 2px 8px;
        border-radius: 4px;
        font-size: 0.72rem;
        font-weight: 600;
        margin-right: 6px;
    }
    .sub-title {
        font-size: 1.02rem;
        font-weight: 700;
        color: #0F172A;
        margin: 8px 0 4px 0;
    }
    .sub-amount {
        display: inline-block;
        background: #ECFDF5;
        color: #047857;
        border: 1px solid #A7F3D0;
        padding: 4px 12px;
        border-radius: 6px;
        font-size: 0.9rem;
        font-weight: 700;
        font-variant-numeric: tabular-nums;
        white-space: nowrap;
    }
    .sub-body {
        font-size: 0.84rem;
        color: #334155;
        margin: 6px 0 4px 0;
        line-height: 1.55;
    }
    .sub-note {
        font-size: 0.79rem;
        color: #64748B;
        margin-bottom: 10px;
    }
    .sub-footer {
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 8px;
        border-top: 1px solid #F1F5F9;
        padding-top: 10px;
        font-size: 0.76rem;
        color: #64748B;
    }
    .sub-link {
        background-color: #1E3A5F;
        color: #FFFFFF !important;
        padding: 5px 12px;
        border-radius: 6px;
        text-decoration: none;
        font-size: 0.78rem;
        font-weight: 600;
    }
    .sub-link:hover {
        background-color: #152B47;
    }

    /* 凡例チップ */
    .legend-row {
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 16px;
        font-size: 0.78rem;
        color: #475569;
        margin: 6px 0 8px 0;
    }
    .legend-dot {
        display: inline-block;
        width: 10px;
        height: 10px;
        border-radius: 50%;
        margin-right: 5px;
        vertical-align: middle;
    }

    /* データフレームの見た目調整 */
    [data-testid="stDataFrame"] {
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        overflow: hidden;
        background: #FFFFFF;
    }

    /* モバイル最適化 */
    @media (max-width: 768px) {
        .block-container {
            padding-top: 1.2rem !important;
            padding-left: 0.8rem !important;
            padding-right: 0.8rem !important;
        }
        .app-title { font-size: 1.3rem !important; }
        .kpi-value { font-size: 1.35rem !important; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# パスワード認証
# ============================================================

def check_password():
    try:
        correct_password = st.secrets["password"]
    except (FileNotFoundError, KeyError):
        return True

    if st.session_state.get("password_correct", False):
        return True

    st.markdown(
        """
        <div style="max-width: 420px; margin: 60px auto 16px auto;">
            <div style="font-size: 0.72rem; font-weight: 700; letter-spacing: 0.1em; color: #2563EB; text-transform: uppercase;">
                AICHI MARKET ANALYTICS
            </div>
            <h2 style="margin: 4px 0 6px 0; font-size: 1.5rem; color: #0F172A;">商圏エリア分析ダッシュボード</h2>
            <p style="font-size: 0.85rem; color: #64748B; margin-bottom: 18px;">
                社内限定コンテンツです。閲覧用パスワードを入力してください。
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    _, center_col, _ = st.columns([1, 1.2, 1])
    with center_col:
        password = st.text_input("パスワード", type="password", key="password_input")
        if st.button("サインイン", type="primary", use_container_width=True):
            if password == correct_password:
                st.session_state["password_correct"] = True
                st.rerun()
            else:
                st.error("パスワードが正しくありません。")
    return False


if not check_password():
    st.stop()


# ============================================================
# データ読み込み & 更新ユーティリティ
# ============================================================

def get_data_cache_key():
    """CSVファイルの更新時刻とサイズをキャッシュキーにし、データ更新時に自動再読込する"""
    filenames = ("population.csv", "housing.csv", "migration_od.csv", "subsidies.csv")
    sig = []
    for name in filenames:
        path = os.path.join(DATA_DIR, name)
        if os.path.exists(path):
            st_info = os.stat(path)
            sig.append((name, st_info.st_mtime_ns, st_info.st_size))
        else:
            sig.append((name, 0, 0))
    return tuple(sig)


def get_latest_file_date(filenames=("population.csv", "housing.csv", "migration_od.csv")):
    latest_ts = 0.0
    for name in filenames:
        path = os.path.join(DATA_DIR, name)
        if os.path.exists(path):
            latest_ts = max(latest_ts, os.path.getmtime(path))
    if latest_ts <= 0:
        return "不明"
    return datetime.fromtimestamp(latest_ts, tz=JST).strftime("%Y-%m-%d %H:%M")


def run_estat_refresh(include_od=False):
    """scripts/fetch_data.py を安全に呼び出して最新e-Statデータを再取得する"""
    script_path = os.path.join(SCRIPTS_DIR, "fetch_data.py")
    if not os.path.exists(script_path):
        raise FileNotFoundError("scripts/fetch_data.py が見つかりません。")

    spec = importlib.util.spec_from_file_location("fetch_data_module", script_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    api_key = ""
    try:
        api_key = str(st.secrets.get("ESTAT_API_KEY", "")).strip()
    except (FileNotFoundError, KeyError):
        api_key = ""
    if not api_key:
        api_key = os.environ.get("ESTAT_API_KEY", "").strip()
    if api_key:
        mod.APP_ID = api_key

    mod.fetch_population_extended()
    mod.fetch_housing_extended()
    if include_od:
        mod.fetch_migration_od()


@st.cache_data(ttl=3600)
def load_data(cache_key):
    pop_path = os.path.join(DATA_DIR, "population.csv")
    housing_path = os.path.join(DATA_DIR, "housing.csv")
    od_path = os.path.join(DATA_DIR, "migration_od.csv")
    subsidy_path = os.path.join(DATA_DIR, "subsidies.csv")

    dfs = {}
    if os.path.exists(pop_path):
        df_p = pd.read_csv(pop_path, dtype={"city_code": str, "year": str})
        df_p["value"] = pd.to_numeric(df_p["value"], errors="coerce")
        df_p["year"] = df_p["year"].astype(str)
        dfs["population"] = df_p
    else:
        dfs["population"] = pd.DataFrame()

    if os.path.exists(housing_path):
        df_h = pd.read_csv(housing_path, dtype={"city_code": str, "year": str})
        df_h["value"] = pd.to_numeric(df_h["value"], errors="coerce")
        df_h["year"] = df_h["year"].astype(str)
        dfs["housing"] = df_h
    else:
        dfs["housing"] = pd.DataFrame()

    if os.path.exists(od_path):
        df_od = pd.read_csv(od_path, dtype={"city_code": str, "partner_code": str, "year": str})
        df_od["persons"] = pd.to_numeric(df_od["persons"], errors="coerce")
        df_od["partner_code"] = df_od["partner_code"].astype(str).str.zfill(5)
        dfs["migration_od"] = df_od
    else:
        dfs["migration_od"] = pd.DataFrame()

    if os.path.exists(subsidy_path):
        dfs["subsidies"] = pd.read_csv(subsidy_path)
    else:
        dfs["subsidies"] = pd.DataFrame()

    return dfs


data = load_data(get_data_cache_key())
df_pop = data["population"]
df_housing = data["housing"]
df_od = data["migration_od"]
df_subsidies = data["subsidies"]


# ============================================================
# UIヘルパー & グラフスタイリング
# ============================================================

def render_section_header(title, subtitle=None):
    st.markdown(f'<div class="section-head">{title}</div>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<div class="section-sub">{subtitle}</div>', unsafe_allow_html=True)


def render_kpi_card(label, value_str, unit="", delta_text=None, delta_kind="neu", footnote=""):
    delta_html = ""
    if delta_text:
        cls = {"pos": "delta-pos", "neg": "delta-neg"}.get(delta_kind, "delta-neu")
        delta_html = f'<span class="{cls}">{delta_text}</span>'
    unit_html = f'<span class="kpi-unit">{unit}</span>' if unit else ""
    foot_html = f'<div class="kpi-footer">{delta_html}<span>{footnote}</span></div>' if (delta_html or footnote) else ""
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value_str}{unit_html}</div>
            {foot_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def show_guide(title, rule, meaning, business_point):
    with st.expander(f"指標の定義・見方：{title}"):
        st.markdown(
            f"""
            <div class="guide-grid">
                <div class="guide-row"><span class="guide-key">集計ルール</span>{rule}</div>
                <div class="guide-row"><span class="guide-key">読み取れること</span>{meaning}</div>
                <div class="guide-row"><span class="guide-key">事業活用ヒント</span>{business_point}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def apply_chart_style(fig, title="", y_title="", height=370, show_legend=True, y_tickformat=",", hovermode="x unified", barmode=None):
    layout_kwargs = dict(
        title=dict(text=title, font=dict(size=14, color="#0F172A", family="Inter, Noto Sans JP, sans-serif"), x=0, xanchor="left") if title else None,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(family="Inter, Noto Sans JP, sans-serif", size=12, color="#334155"),
        hovermode=hovermode,
        hoverlabel=dict(bgcolor="#FFFFFF", bordercolor="#CBD5E1", font=dict(size=12, color="#0F172A")),
        margin=dict(l=16, r=16, t=44 if title else 20, b=56 if show_legend else 32),
        height=height,
        xaxis=dict(
            showgrid=False,
            linecolor="#CBD5E1",
            tickfont=dict(color="#475569", size=11),
            title_font=dict(color="#475569", size=12),
        ),
        yaxis=dict(
            title=y_title,
            showgrid=True,
            gridcolor="#E2E8F0",
            zeroline=True,
            zerolinecolor="#CBD5E1",
            tickformat=y_tickformat,
            tickfont=dict(color="#475569", size=11),
            title_font=dict(color="#475569", size=12),
        ),
        showlegend=show_legend,
    )
    if show_legend:
        layout_kwargs["legend"] = dict(
            orientation="h",
            yanchor="top",
            y=-0.18,
            xanchor="left",
            x=0,
            title_text="",
            font=dict(size=11, color="#334155"),
        )
    if barmode:
        layout_kwargs["barmode"] = barmode
    fig.update_layout(**layout_kwargs)
    return fig


def get_indicator_years(df, indicator_code):
    """指定指標コードに実際に存在する年リスト（降順・int）を返す"""
    if df.empty:
        return []
    sub = df[df["indicator_code"] == indicator_code]
    if sub.empty:
        return []
    return sorted(sub["year"].dropna().astype(int).unique(), reverse=True)


def table_height_for_rows(n_rows, min_h=160, max_h=480):
    """全行が見切れないDataFrame高さ"""
    return min(max_h, max(min_h, int(n_rows) * 35 + 42))


def filter_df(df, codes, indicator_code, year_min, year_max):
    if df.empty:
        return pd.DataFrame()
    mask = (
        df["city_code"].isin(codes)
        & (df["indicator_code"] == indicator_code)
        & (df["year"].astype(int) >= year_min)
        & (df["year"].astype(int) <= year_max)
    )
    return df[mask].copy()


def filter_df_multi(df, codes, indicator_codes, year_min, year_max):
    if df.empty:
        return pd.DataFrame()
    mask = (
        df["city_code"].isin(codes)
        & (df["indicator_code"].isin(indicator_codes))
        & (df["year"].astype(int) >= year_min)
        & (df["year"].astype(int) <= year_max)
    )
    return df[mask].copy()


def make_multi_city_figure(df, chart_type, title, unit_suffix="戸", height=390):
    sorted_df = df.sort_values(["year", "city_name"]).copy()
    if chart_type == "折れ線（比較）":
        fig = px.line(
            sorted_df,
            x="year", y="value", color="city_name",
            markers=True,
            color_discrete_map=CITY_COLORS,
            labels={"year": "年", "value": unit_suffix, "city_name": "市"},
        )
        fig.update_traces(
            line=dict(width=2.3),
            marker=dict(size=5),
            hovertemplate=f"%{{fullData.name}}：%{{y:,.0f}} {unit_suffix}<extra></extra>",
        )
        apply_chart_style(fig, title=title, y_title=unit_suffix, height=height)
    elif chart_type == "積上棒（合計・構成）":
        fig = px.bar(
            sorted_df,
            x="year", y="value", color="city_name",
            barmode="stack",
            color_discrete_map=CITY_COLORS,
            labels={"year": "年", "value": unit_suffix, "city_name": "市"},
        )
        fig.update_traces(
            marker_line_width=0.5,
            marker_line_color="#FFFFFF",
            hovertemplate=f"%{{fullData.name}}：%{{y:,.0f}} {unit_suffix}<extra></extra>",
        )
        apply_chart_style(fig, title=title, y_title=unit_suffix, height=height, barmode="stack")
    else:
        fig = px.bar(
            sorted_df,
            x="year", y="value", color="city_name",
            barmode="group",
            color_discrete_map=CITY_COLORS,
            labels={"year": "年", "value": unit_suffix, "city_name": "市"},
        )
        fig.update_traces(
            hovertemplate=f"%{{fullData.name}}：%{{y:,.0f}} {unit_suffix}<extra></extra>",
        )
        apply_chart_style(fig, title=title, y_title=unit_suffix, height=height, barmode="group")
        fig.update_layout(bargap=0.22, bargroupgap=0.08)

    fig.update_xaxes(type="category")
    return fig


def make_pivot_table(df, value_col="value", index_col="year", columns_col="city_name"):
    if df.empty:
        return pd.DataFrame()
    pivot = df.pivot_table(
        values=value_col, index=index_col, columns=columns_col, aggfunc="first"
    )
    return pivot.sort_index(ascending=False)


def download_button(df, filename, label="CSVダウンロード"):
    csv_data = df.to_csv(index=True, encoding="utf-8-sig")
    st.download_button(
        label=label,
        data=csv_data,
        file_name=filename,
        mime="text/csv",
        use_container_width=False,
    )


def format_od_partner_name(row):
    code = str(row["partner_code"]).zfill(5)
    name = str(row["partner_name"])
    if code in NAGOYA_WARD_CODES and not name.startswith("名古屋市"):
        return f"名古屋市 {name}"
    return name


def filter_od_scope(df_city_od, scope_mode):
    """重複集計を防ぎながら粒度別にODデータを抽出"""
    df_tmp = df_city_od.copy()
    df_tmp["partner_code"] = df_tmp["partner_code"].astype(str).str.zfill(5)
    df_tmp = df_tmp[~df_tmp["partner_code"].isin(["00000", "00005"])]

    if scope_mode == "市区町村単位（名古屋市合算）":
        mask = (
            ~df_tmp["partner_code"].str.endswith("000")
            & ~df_tmp["partner_code"].isin(NAGOYA_WARD_CODES)
            & ~df_tmp["partner_code"].isin(TOKYO_WARD_CODES)
        )
        out = df_tmp[mask].copy()
        out["display_name"] = out["partner_name"]
    elif scope_mode == "市区町村単位（名古屋市・区別）":
        mask = (
            ~df_tmp["partner_code"].str.endswith("000")
            & (df_tmp["partner_code"] != "23100")
            & ~df_tmp["partner_code"].isin(TOKYO_WARD_CODES)
        )
        out = df_tmp[mask].copy()
        out["display_name"] = out.apply(format_od_partner_name, axis=1)
    else:  # 都道府県単位
        mask = df_tmp["partner_code"].str.endswith("000")
        out = df_tmp[mask].copy()
        out["display_name"] = out["partner_name"]
    return out


def compute_map_view(coords_list, center_lat, center_lon):
    """描画対象の座標群が画面内に収まるよう中心・ズームを自動計算"""
    if len(coords_list) <= 1:
        return center_lat, center_lon, 9.6
    lats = [c[0] for c in coords_list]
    lons = [c[1] for c in coords_list]
    mid_lat = (min(lats) + max(lats)) / 2
    mid_lon = (min(lons) + max(lons)) / 2
    lat_span = max(max(lats) - min(lats), 0.08)
    lon_span = max(max(lons) - min(lons), 0.08)
    span = max(lat_span * 1.4, lon_span)
    # ざっくりMercatorズーム推定
    zoom = max(5.2, min(10.6, math.log2(360.0 / (span * 2.2))))
    return mid_lat, mid_lon, zoom


# ============================================================
# サイドバー（エリア選択・全選択/全解除修正・データ更新ボタン）
# ============================================================

def get_available_cities(areas):
    return [
        CITIES[k]["name"]
        for k in sorted(CITIES.keys())
        if CITIES[k]["area"] in areas
    ]


with st.sidebar:
    st.markdown(
        """
        <div class="sb-brand">
            <div class="sb-brand-eyebrow">Aichi Market Analytics</div>
            <div class="sb-brand-title">商圏エリア分析</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="sb-section-label">対象エリア・自治体</div>', unsafe_allow_html=True)

    if "area_filter_widget" not in st.session_state:
        st.session_state["area_filter_widget"] = ["西三河", "知多"]

    def on_area_filter_change():
        avail = get_available_cities(st.session_state.get("area_filter_widget", []))
        current = st.session_state.get("city_selector", [])
        st.session_state["city_selector"] = [c for c in current if c in avail]

    area_filter = st.multiselect(
        "エリア区分",
        ["西三河", "知多"],
        key="area_filter_widget",
        on_change=on_area_filter_change,
    )

    available_cities = get_available_cities(area_filter)

    if "city_selector" not in st.session_state:
        st.session_state["city_selector"] = list(available_cities)
    else:
        st.session_state["city_selector"] = [
            c for c in st.session_state["city_selector"] if c in available_cities
        ]

    def select_all_cities():
        areas = st.session_state.get("area_filter_widget", ["西三河", "知多"])
        st.session_state["city_selector"] = get_available_cities(areas)

    def clear_all_cities():
        st.session_state["city_selector"] = []

    btn_col1, btn_col2 = st.columns(2)
    btn_col1.button("全選択", on_click=select_all_cities, use_container_width=True, key="btn_select_all")
    btn_col2.button("全解除", on_click=clear_all_cities, use_container_width=True, key="btn_clear_all")

    selected_cities = st.multiselect(
        "対象市（複数選択可）",
        options=available_cities,
        key="city_selector",
        placeholder="市を選択してください",
    )

    st.markdown('<div class="sb-section-label">表示期間</div>', unsafe_allow_html=True)
    year_range_pop = st.slider(
        "人口・世帯データ",
        min_value=1980, max_value=2025,
        value=(2000, 2024),
        key="year_pop",
    )
    year_range_housing = st.slider(
        "住宅着工データ",
        min_value=2000, max_value=2025,
        value=(2005, 2024),
        key="year_housing",
    )

    st.markdown('<div class="sb-section-label">データ管理・更新</div>', unsafe_allow_html=True)
    latest_data_date = get_latest_file_date()
    refreshed_label = st.session_state.get("last_refreshed_at", "")
    st.markdown(
        f"""
        <div class="sb-status-card">
            <div class="sb-status-row">
                <span><span class="sb-status-dot"></span>データ状態</span>
                <b>稼働中</b>
            </div>
            <div style="margin-top: 4px; color: #64748B;">
                最終ファイル更新: <b>{latest_data_date}</b><br>
                人口 {len(df_pop):,}行 / 着工・ストック {len(df_housing):,}行 / 移動 {len(df_od):,}行
                {f'<br>画面再読込: {refreshed_label}' if refreshed_label else ''}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button("最新データを再読込", use_container_width=True, key="btn_reload_cache"):
        st.cache_data.clear()
        st.session_state["last_refreshed_at"] = datetime.now(JST).strftime("%H:%M:%S")
        st.toast("データを最新状態で再読み込みしました。")
        st.rerun()

    include_od_refresh = st.checkbox(
        "移動ODデータも同時取得（約30秒）",
        value=False,
        key="chk_include_od",
    )
    if st.button("e-Stat APIから今すぐ更新", type="primary", use_container_width=True, key="btn_fetch_estat"):
        with st.spinner("e-Stat APIから最新データを取得中..."):
            try:
                run_estat_refresh(include_od=include_od_refresh)
                st.cache_data.clear()
                st.session_state["last_refreshed_at"] = datetime.now(JST).strftime("%H:%M:%S")
                st.success("e-Stat APIから最新データを更新しました。")
                st.rerun()
            except Exception as exc:
                st.error(f"取得に失敗しました（既存データは保護されています）: {exc}")

    st.caption(
        f"恒久更新は毎月5日自動実行（[GitHub Actions手動実行]({GITHUB_ACTIONS_URL})）。"
        "ボタンによる直接取得は再起動時にGitHub側のCSVへ戻ります。"
    )


selected_codes = [CITY_NAMES[name] for name in selected_cities if name in CITY_NAMES]

# ============================================================
# トップヘッダー
# ============================================================

scope_text = "、".join(selected_cities) if selected_cities else "未選択"
st.markdown(
    f"""
    <div class="app-header">
        <div>
            <div class="app-eyebrow">Aichi Real Estate &amp; Housing Intelligence</div>
            <h1 class="app-title">商圏エリア分析ダッシュボード</h1>
            <div class="app-scope-line">対象市（{len(selected_cities)}市）：{scope_text}</div>
        </div>
        <div class="app-meta-pill">データ最終更新：{latest_data_date}（JST）</div>
    </div>
    """,
    unsafe_allow_html=True,
)

if not selected_codes:
    st.markdown(
        '<div class="notice-bar">左のサイドバーから対象市を1つ以上選択してください（「全選択」ボタンで一括選択できます）。</div>',
        unsafe_allow_html=True,
    )
    st.stop()


# ============================================================
# タブ構成（シンプル・洗練ラベル）
# ============================================================

tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "サマリー",
    "人口・世帯",
    "人口移動",
    "住宅着工",
    "ストック・空き家",
    "補助金ナビ",
    "指標解説",
])


# ============================================================
# タブ1: サマリー・KPI
# ============================================================

with tab1:
    if not df_housing.empty:
        starts_years = get_indicator_years(df_housing, "H1800")
        if not starts_years:
            starts_years = sorted(df_housing["year"].dropna().astype(int).unique(), reverse=True)
        max_year = starts_years[0] if starts_years else 2024
        prev_year = starts_years[1] if len(starts_years) > 1 else max_year - 1

        p_col1, p_col2, p_col3 = st.columns([2.4, 1.5, 2.1])
        with p_col1:
            period_mode = st.radio(
                "着工データの基準年",
                [f"最新年（{max_year}年）", f"前年（{prev_year}年）", "任意指定"],
                horizontal=True,
                key="summary_period_mode",
            )
        with p_col2:
            if period_mode == f"最新年（{max_year}年）":
                target_year = max_year
            elif period_mode == f"前年（{prev_year}年）":
                target_year = prev_year
            else:
                target_year = st.selectbox("基準年を選択", starts_years, index=0, key="custom_target_year")
        with p_col3:
            st.markdown(
                f'<div style="padding-top: 26px; font-size: 0.8rem; color: #64748B;">着工は{target_year - 1}年比、人口は直近国勢調査年を参照</div>',
                unsafe_allow_html=True,
            )

        # 総人口（A1101）に実在する年のみから基準年・前回年を決定
        pop_years = get_indicator_years(df_pop, "A1101")
        matched_pop_years = [y for y in pop_years if y <= target_year]
        target_pop_year = matched_pop_years[0] if matched_pop_years else (pop_years[0] if pop_years else 2020)
        prev_pop_candidates = [y for y in pop_years if y < target_pop_year]
        prior_pop_year = prev_pop_candidates[0] if prev_pop_candidates else None

        target_starts = df_housing[
            (df_housing["city_code"].isin(selected_codes))
            & (df_housing["year"].astype(int) == target_year)
        ].copy()
        prior_starts = df_housing[
            (df_housing["city_code"].isin(selected_codes))
            & (df_housing["year"].astype(int) == target_year - 1)
        ].copy()
        target_pop = df_pop[
            (df_pop["city_code"].isin(selected_codes))
            & (df_pop["indicator_code"] == "A1101")
            & (df_pop["year"].astype(int) == target_pop_year)
        ].copy() if not df_pop.empty else pd.DataFrame()
        prior_pop = df_pop[
            (df_pop["city_code"].isin(selected_codes))
            & (df_pop["indicator_code"] == "A1101")
            & (df_pop["year"].astype(int) == prior_pop_year)
        ].copy() if (not df_pop.empty and prior_pop_year is not None) else pd.DataFrame()

        def get_sum(df, ind_code):
            if df.empty:
                return 0
            sub = df[df["indicator_code"] == ind_code]
            return sub["value"].sum() if not sub.empty else 0

        def delta_meta(curr, prior, unit="戸", note="前年比"):
            if prior <= 0:
                return None, "neu", ""
            diff = curr - prior
            pct = (diff / prior) * 100
            kind = "pos" if diff > 0 else ("neg" if diff < 0 else "neu")
            return f"{diff:+,.0f} {unit} ({pct:+.1f}%)", kind, note

        tot_pop = target_pop["value"].sum() if not target_pop.empty else 0
        prior_tot_pop = prior_pop["value"].sum() if not prior_pop.empty else 0
        d_pop, k_pop, f_pop = delta_meta(
            tot_pop, prior_tot_pop, unit="人", note=f"{prior_pop_year}年比" if prior_pop_year else ""
        )

        tot_starts = get_sum(target_starts, "H1800")
        tot_mochiya = get_sum(target_starts, "H1801")
        tot_kashiya = get_sum(target_starts, "H1802")
        tot_bunjou = get_sum(target_starts, "H1803")

        d_tot, k_tot, f_tot = delta_meta(tot_starts, get_sum(prior_starts, "H1800"))
        d_moc, k_moc, _ = delta_meta(tot_mochiya, get_sum(prior_starts, "H1801"))
        d_kas, k_kas, _ = delta_meta(tot_kashiya, get_sum(prior_starts, "H1802"))
        d_bun, k_bun, _ = delta_meta(tot_bunjou, get_sum(prior_starts, "H1803"))

        k1, k2, k3, k4, k5 = st.columns(5)
        with k1:
            render_kpi_card(
                f"総人口（{target_pop_year}年）", f"{tot_pop:,.0f}", "人",
                d_pop, k_pop, f_pop or "国勢調査（5年周期）",
            )
        with k2:
            render_kpi_card(f"年間着工計（{target_year}年）", f"{tot_starts:,.0f}", "戸", d_tot, k_tot, f_tot)
        with k3:
            render_kpi_card("持家（注文）", f"{tot_mochiya:,.0f}", "戸", d_moc, k_moc, "前年比")
        with k4:
            render_kpi_card("貸家（アパート）", f"{tot_kashiya:,.0f}", "戸", d_kas, k_kas, "前年比")
        with k5:
            render_kpi_card("分譲住宅", f"{tot_bunjou:,.0f}", "戸", d_bun, k_bun, "建売＋マンション")

        render_section_header(
            f"自治体別ランキング比較（全{len(selected_cities)}市）",
            f"人口規模（国勢調査 {target_pop_year}年）と新設住宅着工（{target_year}年）の全体像",
        )
        rank_col1, rank_col2 = st.columns(2)

        with rank_col1:
            st.markdown(f"**人口規模ランキング（{target_pop_year}年）**")
            if not target_pop.empty:
                rank_pop = target_pop[["city_code", "city_name", "value"]].copy()
                rank_pop["value"] = rank_pop["value"].fillna(0).astype(int)
                if not prior_pop.empty:
                    pp_map = prior_pop.set_index("city_code")["value"].to_dict()
                    rank_pop["前回比"] = rank_pop.apply(
                        lambda r: ((r["value"] - pp_map[r["city_code"]]) / pp_map[r["city_code"]] * 100)
                        if r["city_code"] in pp_map and pp_map[r["city_code"]] > 0 else None,
                        axis=1,
                    )
                else:
                    rank_pop["前回比"] = None
                rank_pop = rank_pop.sort_values("value", ascending=False).reset_index(drop=True)
                total_p = rank_pop["value"].sum()
                rank_pop["構成比"] = (rank_pop["value"] / total_p * 100) if total_p > 0 else 0.0
                rank_pop.insert(0, "順位", rank_pop.index + 1)
                rank_pop_disp = rank_pop[["順位", "city_name", "value", "前回比", "構成比"]].rename(
                    columns={"city_name": "自治体", "value": "人口（人）"}
                )
                st.dataframe(
                    rank_pop_disp,
                    hide_index=True,
                    use_container_width=True,
                    height=table_height_for_rows(len(rank_pop_disp)),
                    column_config={
                        "順位": st.column_config.NumberColumn(width="small", format="%d位"),
                        "人口（人）": st.column_config.ProgressColumn(
                            "人口（人）",
                            format="%,d",
                            min_value=0,
                            max_value=int(rank_pop_disp["人口（人）"].max() or 1),
                        ),
                        "前回比": st.column_config.NumberColumn(
                            f"{prior_pop_year}年比" if prior_pop_year else "前回比",
                            format="%+.1f%%",
                        ),
                        "構成比": st.column_config.NumberColumn(format="%.1f%%"),
                    },
                )
            else:
                st.info("該当する人口データがありません。")

        starts_sub = target_starts[target_starts["indicator_code"] == "H1800"].copy()
        prior_starts_sub = prior_starts[prior_starts["indicator_code"] == "H1800"].copy()
        with rank_col2:
            st.markdown(f"**新設住宅着工戸数ランキング（{target_year}年）**")
            if not starts_sub.empty:
                rank_starts = starts_sub[["city_code", "city_name", "value"]].copy()
                rank_starts["value"] = rank_starts["value"].fillna(0).astype(int)
                if not prior_starts_sub.empty:
                    ps_map = prior_starts_sub.set_index("city_code")["value"].to_dict()
                    rank_starts["前年比"] = rank_starts.apply(
                        lambda r: ((r["value"] - ps_map[r["city_code"]]) / ps_map[r["city_code"]] * 100)
                        if r["city_code"] in ps_map and ps_map[r["city_code"]] > 0 else None,
                        axis=1,
                    )
                else:
                    rank_starts["前年比"] = None
                rank_starts = rank_starts.sort_values("value", ascending=False).reset_index(drop=True)
                total_s = rank_starts["value"].sum()
                rank_starts["構成比"] = (rank_starts["value"] / total_s * 100) if total_s > 0 else 0.0
                rank_starts.insert(0, "順位", rank_starts.index + 1)
                rank_starts_disp = rank_starts[["順位", "city_name", "value", "前年比", "構成比"]].rename(
                    columns={"city_name": "自治体", "value": "着工戸数"}
                )
                st.dataframe(
                    rank_starts_disp,
                    hide_index=True,
                    use_container_width=True,
                    height=table_height_for_rows(len(rank_starts_disp)),
                    column_config={
                        "順位": st.column_config.NumberColumn(width="small", format="%d位"),
                        "着工戸数": st.column_config.ProgressColumn(
                            "着工戸数（戸）",
                            format="%,d",
                            min_value=0,
                            max_value=int(rank_starts_disp["着工戸数"].max() or 1),
                        ),
                        "前年比": st.column_config.NumberColumn("前年比", format="%+.1f%%"),
                        "構成比": st.column_config.NumberColumn(format="%.1f%%"),
                    },
                )

        # 商圏シェア横棒グラフ（指標切替可）
        render_section_header("市町村別 ボリューム・シェア比較（横棒グラフ）")
        share_metric = st.radio(
            "表示する指標",
            [
                f"着工戸数 合計（{target_year}年）",
                f"持家・注文住宅（{target_year}年）",
                f"貸家・アパート（{target_year}年）",
                f"分譲住宅（{target_year}年）",
                f"総人口（{target_pop_year}年）",
            ],
            horizontal=True,
            key="summary_share_metric",
        )
        if share_metric.startswith("総人口"):
            share_df = target_pop[["city_name", "value"]].copy()
            share_unit = "人"
        else:
            code_lookup = {
                f"着工戸数 合計（{target_year}年）": "H1800",
                f"持家・注文住宅（{target_year}年）": "H1801",
                f"貸家・アパート（{target_year}年）": "H1802",
                f"分譲住宅（{target_year}年）": "H1803",
            }
            share_df = target_starts[target_starts["indicator_code"] == code_lookup[share_metric]][["city_name", "value"]].copy()
            share_unit = "戸"

        if not share_df.empty:
            share_df["value"] = share_df["value"].fillna(0)
            share_df = share_df.sort_values("value", ascending=True)
            denom = share_df["value"].sum()
            fig_share = px.bar(
                share_df,
                x="value", y="city_name",
                orientation="h",
                color="city_name",
                color_discrete_map=CITY_COLORS,
                text=share_df["value"].apply(
                    lambda v: f"{v:,.0f}{share_unit} ({v / denom * 100:.1f}%)" if denom > 0 else f"{v:,.0f}{share_unit}"
                ),
            )
            fig_share.update_traces(
                textposition="outside",
                hovertemplate=f"%{{y}}：%{{x:,.0f}} {share_unit}<extra></extra>",
                cliponaxis=False,
            )
            apply_chart_style(
                fig_share,
                y_title="",
                height=max(280, len(share_df) * 34 + 64),
                show_legend=False,
                hovermode="y",
            )
            fig_share.update_xaxes(title=f"数量（{share_unit}）", tickformat=",", showgrid=True, gridcolor="#E2E8F0")
            fig_share.update_yaxes(showgrid=False)
            st.plotly_chart(fig_share, use_container_width=True)
    else:
        st.markdown(
            '<div class="notice-bar">住宅着工データが読み込まれていません。左サイドバーの「最新データを再読込」または「e-Stat APIから今すぐ更新」をお試しください。</div>',
            unsafe_allow_html=True,
        )


# ============================================================
# タブ2: 人口・世帯
# ============================================================

with tab2:
    if not df_pop.empty:
        y_min, y_max = year_range_pop

        # 1. 自治体間の人口・世帯 横並び比較（基準年・比較年を選択可能）
        render_section_header(
            "1. 自治体別の人口・世帯 横並び比較",
            "選択した全市の規模・人口増減率・単身/核家族比率・持ち家/民営借家比率を一画面で比較",
        )
        pop_years_avail = get_indicator_years(df_pop, "A1101")
        if pop_years_avail:
            pc1, pc2, pc3 = st.columns([1.2, 1.2, 3.0])
            with pc1:
                pop_base_year = st.selectbox("基準年（国勢調査）", pop_years_avail, index=0, key="pop_cmp_base_year")
            with pc2:
                older_years = [y for y in pop_years_avail if y < pop_base_year]
                pop_comp_year = st.selectbox(
                    "比較年（増減率計算）",
                    older_years if older_years else [pop_base_year],
                    index=0,
                    key="pop_cmp_prev_year",
                )
            with pc3:
                pop_cmp_metric = st.radio(
                    "横棒グラフの指標",
                    ["総人口", "人口増減率（%）", "一般世帯数", "単身世帯比率（%）", "核家族比率（%）", "民営借家比率（2023年）"],
                    horizontal=True,
                    key="pop_cmp_metric",
                )

            def get_ind_map(df_src, ind_code, yr):
                if df_src.empty:
                    return {}
                s = df_src[
                    (df_src["city_code"].isin(selected_codes))
                    & (df_src["indicator_code"] == ind_code)
                    & (df_src["year"].astype(int) == yr)
                ]
                return s.set_index("city_code")["value"].to_dict()

            tenure_years = get_indicator_years(df_housing, "H1310")
            tenure_latest = tenure_years[0] if tenure_years else 2023

            m_pop = get_ind_map(df_pop, "A1101", pop_base_year)
            m_pop_prev = get_ind_map(df_pop, "A1101", pop_comp_year)
            m_hh = get_ind_map(df_pop, "A710101", pop_base_year)
            m_single = get_ind_map(df_pop, "A810105", pop_base_year)
            m_nuclear = get_ind_map(df_pop, "A810102", pop_base_year)
            m_own = get_ind_map(df_housing, "H1310", tenure_latest)
            m_rent_priv = get_ind_map(df_housing, "H1322", tenure_latest)
            m_rent_pub = get_ind_map(df_housing, "H1321", tenure_latest)

            cmp_rows = []
            for code in selected_codes:
                cname = CITIES[code]["name"]
                p_cur = m_pop.get(code, 0) or 0
                p_old = m_pop_prev.get(code, 0) or 0
                p_diff = p_cur - p_old if p_old > 0 else None
                p_pct = (p_diff / p_old * 100) if (p_diff is not None and p_old > 0) else None
                hh_tot = m_hh.get(code, 0) or 0
                single_v = m_single.get(code, 0) or 0
                nuc_v = m_nuclear.get(code, 0) or 0
                single_pct = (single_v / hh_tot * 100) if hh_tot > 0 else None
                nuc_pct = (nuc_v / hh_tot * 100) if hh_tot > 0 else None

                own_v = m_own.get(code, 0) or 0
                rp_v = m_rent_priv.get(code, 0) or 0
                rpub_v = m_rent_pub.get(code, 0) or 0
                t_tot = own_v + rp_v + rpub_v
                own_pct = (own_v / t_tot * 100) if t_tot > 0 else None
                priv_pct = (rp_v / t_tot * 100) if t_tot > 0 else None

                cmp_rows.append({
                    "自治体": cname,
                    "総人口": int(p_cur),
                    "人口増減": int(p_diff) if p_diff is not None else 0,
                    "人口増減率": p_pct,
                    "一般世帯数": int(hh_tot),
                    "単身世帯比率": single_pct,
                    "核家族比率": nuc_pct,
                    "持ち家率": own_pct,
                    "民営借家比率": priv_pct,
                })

            df_pop_cmp = pd.DataFrame(cmp_rows)
            col_map = {
                "総人口": ("総人口", "人", "%,.0f"),
                "人口増減率（%）": ("人口増減率", "%", "+.1f"),
                "一般世帯数": ("一般世帯数", "世帯", "%,.0f"),
                "単身世帯比率（%）": ("単身世帯比率", "%", ".1f"),
                "核家族比率（%）": ("核家族比率", "%", ".1f"),
                "民営借家比率（2023年）": ("民営借家比率", "%", ".1f"),
            }
            m_col, m_unit, m_fmt = col_map[pop_cmp_metric]
            bar_df = df_pop_cmp.dropna(subset=[m_col]).sort_values(m_col, ascending=True)
            if not bar_df.empty:
                fig_pcmp = px.bar(
                    bar_df,
                    x=m_col, y="自治体",
                    orientation="h",
                    color="自治体",
                    color_discrete_map=CITY_COLORS,
                    text=bar_df[m_col].apply(
                        lambda v: f"{v:+,.1f}{m_unit}" if m_fmt.startswith("+") else (f"{v:,.1f}{m_unit}" if m_unit == "%" else f"{v:,.0f}{m_unit}")
                    ),
                )
                fig_pcmp.update_traces(
                    textposition="outside",
                    hovertemplate=f"%{{y}}：%{{x:{',' if m_unit != '%' else '.1f'}}} {m_unit}<extra></extra>",
                    cliponaxis=False,
                )
                apply_chart_style(
                    fig_pcmp,
                    title=f"自治体比較：{pop_cmp_metric}（{pop_base_year}年基準／増減率は{pop_comp_year}年比）",
                    y_title="",
                    height=max(290, len(bar_df) * 34 + 70),
                    show_legend=False,
                    hovermode="y",
                )
                if m_col == "人口増減率":
                    fig_pcmp.add_vline(x=0, line_color="#475569", line_width=1)
                fig_pcmp.update_xaxes(title=f"{pop_cmp_metric}", showgrid=True, gridcolor="#E2E8F0")
                fig_pcmp.update_yaxes(showgrid=False)
                st.plotly_chart(fig_pcmp, use_container_width=True)

            df_pop_cmp_disp = df_pop_cmp.sort_values("総人口", ascending=False).reset_index(drop=True)
            df_pop_cmp_disp.insert(0, "順位", df_pop_cmp_disp.index + 1)
            st.dataframe(
                df_pop_cmp_disp,
                hide_index=True,
                use_container_width=True,
                height=table_height_for_rows(len(df_pop_cmp_disp)),
                column_config={
                    "順位": st.column_config.NumberColumn(width="small", format="%d位"),
                    "総人口": st.column_config.ProgressColumn(
                        f"総人口（{pop_base_year}年）",
                        format="%,d 人",
                        min_value=0,
                        max_value=int(df_pop_cmp_disp["総人口"].max() or 1),
                    ),
                    "人口増減": st.column_config.NumberColumn(f"増減（{pop_comp_year}年比）", format="%+,d 人"),
                    "人口増減率": st.column_config.NumberColumn("増減率", format="%+.1f%%"),
                    "一般世帯数": st.column_config.NumberColumn(f"世帯数（{pop_base_year}年）", format="%,d"),
                    "単身世帯比率": st.column_config.NumberColumn("単身比", format="%.1f%%"),
                    "核家族比率": st.column_config.NumberColumn("核家族比", format="%.1f%%"),
                    "持ち家率": st.column_config.NumberColumn(f"持ち家率({tenure_latest})", format="%.1f%%"),
                    "民営借家比率": st.column_config.NumberColumn(f"民営借家({tenure_latest})", format="%.1f%%"),
                },
            )
            st.download_button(
                "人口・世帯 自治体比較表をCSVダウンロード",
                data=df_pop_cmp_disp.to_csv(index=False, encoding="utf-8-sig"),
                file_name=f"population_comparison_{pop_base_year}.csv",
                mime="text/csv",
            )

        # 2. 長期トレンド比較（人口・世帯・出生・死亡・自然増減）
        render_section_header("2. 長期トレンド比較（人口・世帯・出生／死亡）", "成長エリアか縮小エリアか、時系列の傾きを比較")
        tr_c1, tr_c2 = st.columns([2.2, 2.0])
        with tr_c1:
            trend_metric = st.selectbox(
                "推移を見る指標",
                ["総人口（A1101）", "一般世帯数（A710101）", "出生数（A4101）", "死亡数（A4200）", "自然増減（出生−死亡）"],
                index=0,
                key="pop_trend_metric",
            )
        with tr_c2:
            pop_chart_mode = st.radio(
                "グラフ形式",
                ["折れ線（比較）", "積上棒（合計・構成）", "並列棒"],
                horizontal=True,
                key="pop_total_chart_mode",
            )

        if trend_metric == "自然増減（出生−死亡）":
            df_b = filter_df(df_pop, selected_codes, "A4101", y_min, y_max)
            df_d = filter_df(df_pop, selected_codes, "A4200", y_min, y_max)
            df_nat = pd.merge(
                df_b[["city_code", "city_name", "year", "value"]].rename(columns={"value": "birth"}),
                df_d[["city_code", "city_name", "year", "value"]].rename(columns={"value": "death"}),
                on=["city_code", "city_name", "year"],
                how="inner",
            )
            df_nat["value"] = df_nat["birth"] - df_nat["death"]
            if not df_nat.empty:
                fig_nat = make_multi_city_figure(df_nat, pop_chart_mode, "自然増減（出生数 − 死亡数）の推移", unit_suffix="人", height=370)
                fig_nat.add_hline(y=0, line_dash="dash", line_color="#64748B", line_width=1)
                st.plotly_chart(fig_nat, use_container_width=True)
                piv_nat = make_pivot_table(df_nat)
                st.dataframe(piv_nat.style.format("{:+,.0f}"), use_container_width=True)
                download_button(piv_nat, "natural_change.csv")
        else:
            ind_lookup = {
                "総人口（A1101）": ("A1101", "人"),
                "一般世帯数（A710101）": ("A710101", "世帯"),
                "出生数（A4101）": ("A4101", "人"),
                "死亡数（A4200）": ("A4200", "人"),
            }
            ind_c, ind_u = ind_lookup[trend_metric]
            df_tr = filter_df(df_pop, selected_codes, ind_c, y_min, y_max)
            if not df_tr.empty:
                st.plotly_chart(make_multi_city_figure(df_tr, pop_chart_mode, f"{trend_metric}の推移", unit_suffix=ind_u, height=370), use_container_width=True)
                piv_tr = make_pivot_table(df_tr)
                st.dataframe(piv_tr.style.format("{:,.0f}"), use_container_width=True)
                download_button(piv_tr, f"trend_{ind_c}.csv")

        # 3. 年齢3区分別人口（最新国勢調査）
        render_section_header("3. 年齢3区分別人口（市町村比較）")
        age_codes = {"A1301": "15歳未満（年少）", "A1302": "15-64歳（生産年齢）", "A1303": "65歳以上（老年）"}
        age_years = get_indicator_years(df_pop, "A1301")
        if age_years:
            latest_age_year = age_years[0]
            df_age_latest = df_pop[
                (df_pop["city_code"].isin(selected_codes))
                & (df_pop["indicator_code"].isin(list(age_codes.keys())))
                & (df_pop["year"].astype(int) == latest_age_year)
            ].copy()
            if not df_age_latest.empty:
                df_age_latest["age_group"] = df_age_latest["indicator_code"].map(age_codes)
                fig_age = px.bar(
                    df_age_latest.sort_values("city_name"),
                    x="city_name", y="value", color="age_group",
                    barmode="stack",
                    color_discrete_map={
                        "15歳未満（年少）": "#0D9488",
                        "15-64歳（生産年齢）": "#1E3A5F",
                        "65歳以上（老年）": "#94A3B8",
                    },
                )
                fig_age.update_traces(hovertemplate="%{fullData.name}：%{y:,.0f} 人<extra></extra>")
                apply_chart_style(fig_age, title=f"年齢構成別人口（{latest_age_year}年）", y_title="人口（人）", height=350, barmode="stack")
                st.plotly_chart(fig_age, use_container_width=True)

        # 4. 選択市の深掘り（世帯構成・現住居の所有関係）
        render_section_header("4. 個別自治体の深掘り（世帯構成・所有関係の推移）")
        show_guide(
            "単独世帯（一人暮らし）と核家族世帯（ファミリー）",
            "国勢調査による世帯構造の内訳。単独世帯＝1人暮らし、核家族世帯＝夫婦のみ・夫婦と子・ひとり親と子、その他親族世帯＝二・三世代同居など。",
            "単身世帯が急増している市はワンルーム・1LDKのアパート需要が高く、核家族世帯が多い市は注文・建売住宅の主戦場です。",
            "木造賃貸アパート提案時は「単身比率」、分譲・注文強化時は「核家族世帯数」の伸び率が高い自治体を優先します。",
        )
        dc1, dc2 = st.columns(2)
        with dc1:
            detail_city_hh = st.selectbox("世帯構成を表示する自治体", selected_cities, key="detail_city_hh")
            detail_code_hh = CITY_NAMES.get(detail_city_hh, "")
            if detail_code_hh:
                hh_codes = {
                    "A810105": "単独世帯（一人暮らし）",
                    "A810102": "核家族世帯（ファミリー）",
                    "A810103": "その他親族世帯（二・三世代）",
                }
                df_hh = filter_df_multi(df_pop, [detail_code_hh], list(hh_codes.keys()), 1980, 2025)
                if not df_hh.empty:
                    df_hh["hh_type"] = df_hh["indicator_code"].map(hh_codes)
                    fig_hh = px.bar(
                        df_hh.sort_values("year"),
                        x="year", y="value", color="hh_type",
                        barmode="stack",
                        color_discrete_map={
                            "単独世帯（一人暮らし）": "#D97706",
                            "核家族世帯（ファミリー）": "#1E3A5F",
                            "その他親族世帯（二・三世代）": "#64748B",
                        },
                    )
                    fig_hh.update_traces(hovertemplate="%{fullData.name}：%{y:,.0f} 世帯<extra></extra>")
                    apply_chart_style(fig_hh, title=f"{detail_city_hh}：世帯構成の推移", y_title="世帯数", height=340, barmode="stack")
                    fig_hh.update_xaxes(type="category")
                    st.plotly_chart(fig_hh, use_container_width=True)
        with dc2:
            detail_city_tenure = st.selectbox("所有関係を表示する自治体", selected_cities, key="detail_city_tenure")
            detail_code_tenure = CITY_NAMES.get(detail_city_tenure, "")
            if detail_code_tenure and not df_housing.empty:
                tenure_codes = {
                    "H1310": "持ち家世帯",
                    "H1322": "民営借家（アパート等）",
                    "H1321": "公営・UR借家",
                }
                df_tenure = filter_df_multi(df_housing, [detail_code_tenure], list(tenure_codes.keys()), 1980, 2025)
                if not df_tenure.empty:
                    df_tenure["tenure_type"] = df_tenure["indicator_code"].map(tenure_codes)
                    fig_tenure = px.bar(
                        df_tenure.sort_values("year"),
                        x="year", y="value", color="tenure_type",
                        barmode="stack",
                        color_discrete_map={
                            "持ち家世帯": "#1E3A5F",
                            "民営借家（アパート等）": "#0D9488",
                            "公営・UR借家": "#94A3B8",
                        },
                    )
                    fig_tenure.update_traces(hovertemplate="%{fullData.name}：%{y:,.0f} 世帯<extra></extra>")
                    apply_chart_style(fig_tenure, title=f"{detail_city_tenure}：現住居の所有関係別世帯数", y_title="世帯数", height=340, barmode="stack")
                    fig_tenure.update_xaxes(type="category")
                    st.plotly_chart(fig_tenure, use_container_width=True)
    else:
        st.markdown(
            '<div class="notice-bar">人口データが読み込まれていません。左サイドバーの「最新データを再読込」または「e-Stat APIから今すぐ更新」をお試しください。</div>',
            unsafe_allow_html=True,
        )


# ============================================================
# タブ3: 人口移動（分かりやすいフローマップ & 差引分析テーブル）
# ============================================================

with tab3:
    render_section_header(
        "1. 転入元・転出先フロー分析（2022年・住民基本台帳人口移動報告）",
        "選択した自治体に「どこから流入しているか」「どこへ流出し、差引で勝ち越しているか」を比較",
    )

    if not df_od.empty:
        c1, c2, c3, c4 = st.columns([1.4, 2.2, 1.8, 1.2])
        with c1:
            selected_map_city = st.selectbox("中心自治体", selected_cities, key="map_city_select")
        with c2:
            od_scope = st.selectbox(
                "相手先の集計単位",
                ["市区町村単位（名古屋市合算）", "市区町村単位（名古屋市・区別）", "都道府県単位"],
                index=0,
                key="od_scope_mode",
            )
        with c3:
            flow_display_mode = st.radio(
                "地図に表示する流れ",
                ["流入元（どこから）", "流出先（どこへ）", "両方"],
                horizontal=True,
                key="flow_display_mode",
            )
        with c4:
            top_n = st.slider(
                "地図上の線の数（上位N件）",
                min_value=3, max_value=10, value=5,
                key="map_top_n",
                help="地図が線で混み合わないよう、移動人数が多い上位N自治体だけ地図上に線を描画します。下のグラフ・一覧表は全順位を確認できます。",
            )

        city_od_raw = df_od[df_od["city_name"] == selected_map_city].copy()

        # 愛知県内（23000）合計サマリー
        def get_od_val(df_src, pcode, ftype):
            s = df_src[(df_src["partner_code"] == pcode) & (df_src["flow_type"] == ftype)]["persons"]
            return int(s.sum()) if not s.empty else 0

        aichi_in = get_od_val(city_od_raw, "23000", "転入元（流入元）")
        aichi_out = get_od_val(city_od_raw, "23000", "転出先（流出先）")
        aichi_net = aichi_in - aichi_out

        # 県外（23000以外の都道府県計）合計（公表値ベース）
        pref_df = city_od_raw[
            city_od_raw["partner_code"].str.endswith("000")
            & ~city_od_raw["partner_code"].isin(["00000", "00005", "23000"])
        ]
        other_in = int(pref_df[pref_df["flow_type"] == "転入元（流入元）"]["persons"].sum())
        other_out = int(pref_df[pref_df["flow_type"] == "転出先（流出先）"]["persons"].sum())
        other_net = other_in - other_out

        mk1, mk2, mk3, mk4 = st.columns(4)
        with mk1:
            render_kpi_card("愛知県内 転入", f"{aichi_in:,.0f}", "人", footnote="県内自治体からの流入計")
        with mk2:
            render_kpi_card("愛知県内 転出", f"{aichi_out:,.0f}", "人", footnote="県内自治体への流出計")
        with mk3:
            net_kind = "pos" if aichi_net > 0 else ("neg" if aichi_net < 0 else "neu")
            net_label = "流入超過" if aichi_net > 0 else ("流出超過" if aichi_net < 0 else "均衡")
            render_kpi_card("県内 差引（純移動）", f"{aichi_net:+,.0f}", "人", net_label, net_kind, "転入 − 転出")
        with mk4:
            o_kind = "pos" if other_net > 0 else ("neg" if other_net < 0 else "neu")
            render_kpi_card("県外 差引（公表計）", f"{other_net:+,.0f}", "人", f"転入{other_in:,}/転出{other_out:,}", o_kind, "10人未満は非公表")

        # 集計単位で重複除外
        scoped = filter_od_scope(city_od_raw, od_scope)
        in_agg = (
            scoped[scoped["flow_type"] == "転入元（流入元）"]
            .groupby("display_name", as_index=False)["persons"]
            .sum()
            .rename(columns={"persons": "流入人数"})
        )
        out_agg = (
            scoped[scoped["flow_type"] == "転出先（流出先）"]
            .groupby("display_name", as_index=False)["persons"]
            .sum()
            .rename(columns={"persons": "流出人数"})
        )

        # 流入・流出を1つの統合テーブルに突き合わせ
        od_merged = pd.merge(in_agg, out_agg, on="display_name", how="outer").fillna(0)
        od_merged["流入人数"] = od_merged["流入人数"].astype(int)
        od_merged["流出人数"] = od_merged["流出人数"].astype(int)
        od_merged["差引（純移動）"] = od_merged["流入人数"] - od_merged["流出人数"]
        od_merged["総移動人数"] = od_merged["流入人数"] + od_merged["流出人数"]
        total_in_scope = max(1, int(od_merged["流入人数"].sum()))
        total_out_scope = max(1, int(od_merged["流出人数"].sum()))
        od_merged["流入構成比"] = od_merged["流入人数"] / total_in_scope * 100
        od_merged["流出構成比"] = od_merged["流出人数"] / total_out_scope * 100
        od_merged["収支区分"] = od_merged["差引（純移動）"].apply(
            lambda d: "流入超過" if d > 0 else ("流出超過" if d < 0 else "均衡")
        )

        inflow_top = od_merged.sort_values("流入人数", ascending=False).head(top_n)
        outflow_top = od_merged.sort_values("流出人数", ascending=False).head(top_n)

        # 地図フローマップ（自動フィットズーム・バブルサイズ比例・読みやすい配色）
        st.markdown(
            f"""
            <div class="legend-row">
                <span><b>地図表示中：上位 {top_n} 自治体</b></span>
                <span><span class="legend-dot" style="background:#0F172A;"></span>中心：{selected_map_city}</span>
                <span><span class="legend-dot" style="background:#2563EB;"></span>転入元（流入）</span>
                <span><span class="legend-dot" style="background:#D97706;"></span>転出先（流出）</span>
                <span style="color:#64748B;">地図上のみ上位{top_n}件を描画（下のグラフ・表はTOP10〜15を表示）</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        center_lat, center_lon = MIGRATION_GEO_COORDS.get(selected_map_city, (34.9892, 136.9984))
        visible_coords = [(center_lat, center_lon)]
        missing_coords = []

        show_in = flow_display_mode in ("流入元（どこから）", "両方")
        show_out = flow_display_mode in ("流出先（どこへ）", "両方")

        all_vals = []
        if show_in:
            all_vals.extend(inflow_top["流入人数"].tolist())
        if show_out:
            all_vals.extend(outflow_top["流出人数"].tolist())
        max_p = max(all_vals) if all_vals else 1

        try:
            use_new_plotly = hasattr(go, "Scattermap")
            MapTraceClass = getattr(go, "Scattermap", None) or getattr(go, "Scattermapbox", None)
            fig_map = go.Figure()

            def line_w(v):
                return max(1.8, min(7.0, 1.8 + (v / max_p) * 5.2))

            def marker_s(v):
                return max(9, min(22, 9 + (v / max_p) * 13))

            if show_in:
                for _, r in inflow_top.iterrows():
                    name = r["display_name"]
                    cnt = int(r["流入人数"])
                    if cnt <= 0:
                        continue
                    if name in MIGRATION_GEO_COORDS:
                        plat, plon = MIGRATION_GEO_COORDS[name]
                        visible_coords.append((plat, plon))
                        fig_map.add_trace(MapTraceClass(
                            mode="lines",
                            lon=[plon, center_lon],
                            lat=[plat, center_lat],
                            line=dict(width=line_w(cnt), color="rgba(37, 99, 235, 0.58)"),
                            hoverinfo="text",
                            text=f"流入：{name} → {selected_map_city}（{cnt:,}人）",
                            showlegend=False,
                        ))
                        fig_map.add_trace(MapTraceClass(
                            mode="markers+text",
                            lon=[plon],
                            lat=[plat],
                            marker=dict(size=marker_s(cnt), color="#2563EB"),
                            text=[f"{name} {cnt:,}人"],
                            textposition="top center",
                            textfont=dict(size=11, color="#1E3A5F"),
                            hoverinfo="text",
                            hovertext=f"流入：{name} → {selected_map_city}<br>人数：{cnt:,}人（構成比 {r['流入構成比']:.1f}%）",
                            showlegend=False,
                        ))
                    else:
                        missing_coords.append(name)

            if show_out:
                for _, r in outflow_top.iterrows():
                    name = r["display_name"]
                    cnt = int(r["流出人数"])
                    if cnt <= 0:
                        continue
                    if name in MIGRATION_GEO_COORDS:
                        plat, plon = MIGRATION_GEO_COORDS[name]
                        visible_coords.append((plat, plon))
                        fig_map.add_trace(MapTraceClass(
                            mode="lines",
                            lon=[center_lon, plon],
                            lat=[center_lat, plat],
                            line=dict(width=line_w(cnt), color="rgba(217, 119, 6, 0.58)"),
                            hoverinfo="text",
                            text=f"流出：{selected_map_city} → {name}（{cnt:,}人）",
                            showlegend=False,
                        ))
                        fig_map.add_trace(MapTraceClass(
                            mode="markers+text",
                            lon=[plon],
                            lat=[plat],
                            marker=dict(size=marker_s(cnt), color="#D97706"),
                            text=[f"{name} {cnt:,}人"],
                            textposition="bottom center",
                            textfont=dict(size=11, color="#92400E"),
                            hoverinfo="text",
                            hovertext=f"流出：{selected_map_city} → {name}<br>人数：{cnt:,}人（構成比 {r['流出構成比']:.1f}%）",
                            showlegend=False,
                        ))
                    else:
                        missing_coords.append(name)

            # 中心市マーカー
            fig_map.add_trace(MapTraceClass(
                mode="markers+text",
                lon=[center_lon],
                lat=[center_lat],
                marker=dict(size=16, color="#0F172A"),
                text=[selected_map_city],
                textposition="bottom right",
                textfont=dict(size=12, color="#0F172A"),
                hoverinfo="text",
                hovertext=f"中心自治体：{selected_map_city}",
                showlegend=False,
            ))

            mid_lat, mid_lon, auto_zoom = compute_map_view(visible_coords, center_lat, center_lon)
            map_cfg = dict(style="carto-positron", center=dict(lat=mid_lat, lon=mid_lon), zoom=auto_zoom)
            if use_new_plotly:
                fig_map.update_layout(map=map_cfg, margin=dict(l=0, r=0, t=8, b=0), height=440)
            else:
                fig_map.update_layout(mapbox=map_cfg, margin=dict(l=0, r=0, t=8, b=0), height=440)

            st.plotly_chart(fig_map, use_container_width=True)
            if missing_coords:
                uniq_missing = list(dict.fromkeys(missing_coords))
                st.caption(f"※ 地図上の座標未登録のため非描画：{', '.join(uniq_missing)}（下の表・グラフには含まれています）")
        except Exception as map_err:
            st.warning(f"地図コンポーネントの表示をスキップしました: {map_err}")

        # 視覚的にすぐ分かる「転入 vs 転出 バランス横棒グラフ」
        render_section_header(
            f"{selected_map_city}：相手先別 転入・転出バランス（総移動TOP10）",
            "青い棒が長いほど『転入元（広告・集客の有力候補）』、オレンジが長いほど『転出先（流出対策エリア）』",
        )
        top10_balance = od_merged.sort_values("総移動人数", ascending=False).head(10).iloc[::-1]
        if not top10_balance.empty:
            fig_bal = go.Figure()
            fig_bal.add_trace(go.Bar(
                y=top10_balance["display_name"],
                x=top10_balance["流入人数"],
                name="転入元（流入）",
                orientation="h",
                marker_color="#2563EB",
                hovertemplate="%{y} からの転入：%{x:,.0f} 人<extra></extra>",
            ))
            fig_bal.add_trace(go.Bar(
                y=top10_balance["display_name"],
                x=top10_balance["流出人数"],
                name="転出先（流出）",
                orientation="h",
                marker_color="#D97706",
                hovertemplate="%{y} への転出：%{x:,.0f} 人<extra></extra>",
            ))
            apply_chart_style(
                fig_bal,
                y_title="",
                height=max(320, len(top10_balance) * 34 + 80),
                barmode="group",
                hovermode="y unified",
            )
            fig_bal.update_xaxes(title="移動人数（人）", tickformat=",", showgrid=True, gridcolor="#E2E8F0")
            fig_bal.update_yaxes(showgrid=False)
            st.plotly_chart(fig_bal, use_container_width=True)

        # 分かりやすい統合テーブル（タブ切り替え：総移動順／流入元順／流出先順）
        render_section_header(
            f"{selected_map_city}：流入・流出・差引 一覧表（{od_scope}）",
            "「流入人数」「流出人数」「差引（流入 − 流出）」を1行にまとめました。プラスは他自治体から勝ち越し（流入超過）です。",
        )
        table_view = st.radio(
            "並び順",
            ["総移動数順（総合TOP15）", "流入元順（どこから多いか）", "流出先順（どこへ多いか）", "流入超過順（勝ち越し順）", "流出超過順（流出大きい順）"],
            horizontal=True,
            key="od_table_sort",
        )
        if table_view == "総移動数順（総合TOP15）":
            tbl_src = od_merged.sort_values("総移動人数", ascending=False).head(15)
        elif table_view == "流入元順（どこから多いか）":
            tbl_src = od_merged.sort_values("流入人数", ascending=False).head(15)
        elif table_view == "流出先順（どこへ多いか）":
            tbl_src = od_merged.sort_values("流出人数", ascending=False).head(15)
        elif table_view == "流入超過順（勝ち越し順）":
            tbl_src = od_merged.sort_values("差引（純移動）", ascending=False).head(15)
        else:
            tbl_src = od_merged.sort_values("差引（純移動）", ascending=True).head(15)

        tbl_disp = tbl_src[["display_name", "流入人数", "流入構成比", "流出人数", "流出構成比", "差引（純移動）", "収支区分"]].reset_index(drop=True)
        tbl_disp.insert(0, "順位", tbl_disp.index + 1)
        tbl_disp = tbl_disp.rename(columns={"display_name": "相手自治体"})

        max_bar = int(max(tbl_disp["流入人数"].max(), tbl_disp["流出人数"].max(), 1))
        st.dataframe(
            tbl_disp,
            hide_index=True,
            use_container_width=True,
            column_config={
                "順位": st.column_config.NumberColumn(width="small", format="%d位"),
                "相手自治体": st.column_config.TextColumn(width="medium"),
                "流入人数": st.column_config.ProgressColumn("流入（転入）", format="%,d 人", min_value=0, max_value=max_bar),
                "流入構成比": st.column_config.NumberColumn("流入比", format="%.1f%%", width="small"),
                "流出人数": st.column_config.ProgressColumn("流出（転出）", format="%,d 人", min_value=0, max_value=max_bar),
                "流出構成比": st.column_config.NumberColumn("流出比", format="%.1f%%", width="small"),
                "差引（純移動）": st.column_config.NumberColumn("差引（流入−流出）", format="%+,d 人"),
                "収支区分": st.column_config.TextColumn("判定", width="small"),
            },
        )
        csv_od = od_merged.sort_values("総移動人数", ascending=False).to_csv(index=False, encoding="utf-8-sig")
        st.download_button(
            "全相手先の移動一覧をCSVダウンロード",
            data=csv_od,
            file_name=f"migration_od_{selected_map_city}.csv",
            mime="text/csv",
        )

    else:
        st.markdown(
            '<div class="notice-bar">人口移動ODデータが読み込まれていません。左サイドバーの「最新データを再読込」をお試しください。</div>',
            unsafe_allow_html=True,
        )

    # 2. 長期推移（A1700 転入者数 / A1702 があれば両方表示）
    render_section_header("2. 長期トレンド：転入者数の推移（e-Stat 社会・人口統計体系）")
    y_min, y_max = year_range_pop
    df_net_mig = filter_df(df_pop, selected_codes, "A1702", y_min, y_max)
    df_in_mig = filter_df(df_pop, selected_codes, "A1700", y_min, y_max)

    if not df_net_mig.empty:
        mig_mode = st.radio("グラフ形式", ["折れ線（比較）", "並列棒"], horizontal=True, key="net_mig_mode")
        fig_net = make_multi_city_figure(df_net_mig, mig_mode, "年間 転入超過数の推移", unit_suffix="人", height=360)
        fig_net.add_hline(y=0, line_dash="dash", line_color="#64748B", line_width=1)
        st.plotly_chart(fig_net, use_container_width=True)
        pivot_net = make_pivot_table(df_net_mig)
        st.dataframe(pivot_net.style.format("{:+,.0f}"), use_container_width=True)
        download_button(pivot_net, "net_migration.csv")
    elif not df_in_mig.empty:
        st.markdown(
            '<div class="info-bar">現在取得しているe-Stat統計表（0000020201）には転入者数（A1700）が収録されており、長期の転入超過数（A1702）は未収録です。参考指標として年間転入者数の推移を表示しています（単年の転入超過は上記セクション1の「県内差引」をご覧ください）。</div>',
            unsafe_allow_html=True,
        )
        in_mode = st.radio("グラフ形式", ["折れ線（比較）", "積上棒（合計・構成）", "並列棒"], horizontal=True, key="in_mig_mode")
        fig_in = make_multi_city_figure(df_in_mig, in_mode, "年間 転入者数の推移（A1700）", unit_suffix="人", height=360)
        st.plotly_chart(fig_in, use_container_width=True)
        pivot_in = make_pivot_table(df_in_mig)
        st.dataframe(pivot_in.style.format("{:,.0f}"), use_container_width=True)
        download_button(pivot_in, "in_migration_a1700.csv")


# ============================================================
# タブ4: 住宅着工（折れ線デフォルト・表示切替で複数市も明瞭に）
# ============================================================

with tab4:
    if not df_housing.empty:
        y_min, y_max = year_range_housing
        hs_years = get_indicator_years(df_housing, "H1800")

        # 1. 指定年度の市町村比較（棒グラフ）
        render_section_header(
            "1. 指定年度の市町村比較（棒グラフ）",
            "年度と住宅種別を選ぶと、選択した全市を戸数の多い順に棒グラフと比較表で一括比較できます",
        )
        yc1, yc2 = st.columns([1.2, 3.2])
        with yc1:
            cmp_year = st.selectbox("比較する年度", hs_years, index=0, key="starts_cmp_single_year")
        with yc2:
            cmp_kind = st.radio(
                "比較する住宅種別",
                ["合計（H1800）", "持家・注文（H1801）", "貸家・アパート（H1802）", "分譲住宅（H1803）", "3区分内訳（積上横棒）"],
                horizontal=True,
                key="starts_cmp_single_kind",
            )

        yr_curr = df_housing[
            (df_housing["city_code"].isin(selected_codes))
            & (df_housing["year"].astype(int) == cmp_year)
        ].copy()
        yr_prev = df_housing[
            (df_housing["city_code"].isin(selected_codes))
            & (df_housing["year"].astype(int) == cmp_year - 1)
        ].copy()

        # 単年・全指標の横並び比較テーブル作成
        hs_rows = []
        for code in selected_codes:
            cname = CITIES[code]["name"]
            c_sub = yr_curr[yr_curr["city_code"] == code].set_index("indicator_code")["value"].to_dict()
            p_sub = yr_prev[yr_prev["city_code"] == code].set_index("indicator_code")["value"].to_dict()
            tot_c = int(c_sub.get("H1800", 0) or 0)
            tot_p = int(p_sub.get("H1800", 0) or 0)
            moc_c = int(c_sub.get("H1801", 0) or 0)
            kas_c = int(c_sub.get("H1802", 0) or 0)
            bun_c = int(c_sub.get("H1803", 0) or 0)
            yoy_pct = ((tot_c - tot_p) / tot_p * 100) if tot_p > 0 else None
            kas_ratio = (kas_c / tot_c * 100) if tot_c > 0 else 0.0
            hs_rows.append({
                "自治体": cname,
                "合計": tot_c,
                "持家（注文）": moc_c,
                "貸家（アパート）": kas_c,
                "分譲住宅": bun_c,
                "前年比": yoy_pct,
                "貸家比率": kas_ratio,
            })

        df_hs_yr = pd.DataFrame(hs_rows)
        if not df_hs_yr.empty:
            tot_all = df_hs_yr["合計"].sum()
            df_hs_yr["構成比"] = (df_hs_yr["合計"] / tot_all * 100) if tot_all > 0 else 0.0

            if cmp_kind == "3区分内訳（積上横棒）":
                order_cities = df_hs_yr.sort_values("合計", ascending=True)["自治体"].tolist()
                melt_df = df_hs_yr.melt(
                    id_vars=["自治体"],
                    value_vars=["持家（注文）", "貸家（アパート）", "分譲住宅"],
                    var_name="利用関係",
                    value_name="戸数",
                )
                melt_df["自治体"] = pd.Categorical(melt_df["自治体"], categories=order_cities, ordered=True)
                fig_yr = px.bar(
                    melt_df.sort_values("自治体"),
                    x="戸数", y="自治体", color="利用関係",
                    orientation="h",
                    barmode="stack",
                    color_discrete_map={
                        "持家（注文）": "#1E3A5F",
                        "貸家（アパート）": "#0D9488",
                        "分譲住宅": "#D97706",
                    },
                )
                fig_yr.update_traces(
                    marker_line_width=0.5, marker_line_color="#FFFFFF",
                    hovertemplate="%{fullData.name}：%{x:,.0f} 戸<extra></extra>",
                )
                apply_chart_style(
                    fig_yr,
                    title=f"{cmp_year}年：市町村別 新設住宅着工戸数（利用関係別内訳）",
                    y_title="",
                    height=max(300, len(order_cities) * 34 + 84),
                    barmode="stack",
                    hovermode="y unified",
                )
                fig_yr.update_xaxes(title="着工戸数（戸）", tickformat=",", showgrid=True, gridcolor="#E2E8F0")
                fig_yr.update_yaxes(showgrid=False)
                st.plotly_chart(fig_yr, use_container_width=True)
            else:
                kind_col_map = {
                    "合計（H1800）": "合計",
                    "持家・注文（H1801）": "持家（注文）",
                    "貸家・アパート（H1802）": "貸家（アパート）",
                    "分譲住宅（H1803）": "分譲住宅",
                }
                kc = kind_col_map[cmp_kind]
                sdf = df_hs_yr.sort_values(kc, ascending=True)
                k_sum = sdf[kc].sum()
                fig_yr = px.bar(
                    sdf,
                    x=kc, y="自治体",
                    orientation="h",
                    color="自治体",
                    color_discrete_map=CITY_COLORS,
                    text=sdf[kc].apply(
                        lambda v: f"{v:,.0f}戸 ({v / k_sum * 100:.1f}%)" if k_sum > 0 else f"{v:,.0f}戸"
                    ),
                )
                fig_yr.update_traces(
                    textposition="outside",
                    hovertemplate="%{y}：%{x:,.0f} 戸<extra></extra>",
                    cliponaxis=False,
                )
                apply_chart_style(
                    fig_yr,
                    title=f"{cmp_year}年：市町村別 {kc} 着工戸数",
                    y_title="",
                    height=max(300, len(sdf) * 34 + 70),
                    show_legend=False,
                    hovermode="y",
                )
                fig_yr.update_xaxes(title="着工戸数（戸）", tickformat=",", showgrid=True, gridcolor="#E2E8F0")
                fig_yr.update_yaxes(showgrid=False)
                st.plotly_chart(fig_yr, use_container_width=True)

            df_hs_disp = df_hs_yr.sort_values("合計", ascending=False).reset_index(drop=True)
            df_hs_disp.insert(0, "順位", df_hs_disp.index + 1)
            st.dataframe(
                df_hs_disp,
                hide_index=True,
                use_container_width=True,
                height=table_height_for_rows(len(df_hs_disp)),
                column_config={
                    "順位": st.column_config.NumberColumn(width="small", format="%d位"),
                    "合計": st.column_config.ProgressColumn(
                        f"合計（{cmp_year}年）",
                        format="%,d 戸",
                        min_value=0,
                        max_value=int(df_hs_disp["合計"].max() or 1),
                    ),
                    "持家（注文）": st.column_config.NumberColumn(format="%,d"),
                    "貸家（アパート）": st.column_config.NumberColumn(format="%,d"),
                    "分譲住宅": st.column_config.NumberColumn(format="%,d"),
                    "前年比": st.column_config.NumberColumn(f"{cmp_year - 1}年比", format="%+.1f%%"),
                    "貸家比率": st.column_config.NumberColumn("貸家比率", format="%.1f%%"),
                    "構成比": st.column_config.NumberColumn("商圏比", format="%.1f%%"),
                },
            )
            st.download_button(
                f"{cmp_year}年 市町村別着工比較表をCSVダウンロード",
                data=df_hs_disp.to_csv(index=False, encoding="utf-8-sig"),
                file_name=f"housing_starts_comparison_{cmp_year}.csv",
                mime="text/csv",
            )

        # 2. 時系列トレンド比較
        render_section_header("2. 新設住宅着工 総戸数の推移（時系列）", "複数年での伸び・景気変動を比較（左サイドバーで年範囲を調整）")
        show_guide(
            "新設住宅着工戸数（合計）",
            "国土交通省『建築着工統計調査』に基づく、その年に工事が始まった新築住宅の総数。",
            "そのエリアで年間どれだけの住宅供給マーケットが存在するかの実寸大。景気・金利・資材価格の影響を直接反映します。",
            "自社の受注シェア（自社年間棟数 ÷ 市の着工数）を測る分母として必須の指標です。",
        )

        df_starts_total = filter_df(df_housing, selected_codes, "H1800", y_min, y_max)
        if not df_starts_total.empty:
            starts_chart_mode = st.radio(
                "表示形式",
                ["折れ線（比較）", "積上棒（合計・構成）", "並列棒"],
                index=0,
                horizontal=True,
                key="starts_total_chart_mode",
            )
            if starts_chart_mode == "並列棒" and len(selected_codes) >= 4:
                st.caption("※ 4市以上を選択中です。特定年度の市町村比較は上記「1. 指定年度の市町村比較」、推移比較は「折れ線」または「積上棒」が分かりやすいです。")
            fig_st = make_multi_city_figure(df_starts_total, starts_chart_mode, "新設住宅着工戸数（合計）の推移", unit_suffix="戸", height=390)
            st.plotly_chart(fig_st, use_container_width=True)

            pivot_st = make_pivot_table(df_starts_total)
            st.dataframe(pivot_st.style.format("{:,.0f}"), use_container_width=True)
            download_button(pivot_st, "housing_starts_total.csv")

        render_section_header("3. 個別自治体の利用関係別内訳（持家・貸家・分譲住宅）")
        show_guide(
            "利用関係別の分類（持家 / 貸家 / 分譲住宅）",
            "持家＝施主が自分で住む（注文住宅）、貸家＝賃貸目的（アパート等）、分譲住宅＝販売目的（建売一戸建て＋分譲マンション）。",
            "それぞれの事業領域（注文住宅・木造賃貸アパート・分譲事業）の地域別ボリュームを示します。",
            "持家比率が高い市＝注文住宅主戦場、貸家が多い市＝アパート提案適地、分譲急増市＝建売・分譲用地仕入れ候補。",
        )

        detail_city = st.selectbox("内訳を表示する自治体", selected_cities, key="detail_city_starts")
        detail_code = CITY_NAMES.get(detail_city, "")

        if detail_code:
            type_codes = {
                "H1801": "持家（注文住宅）",
                "H1802": "貸家（アパート等）",
                "H1803": "分譲住宅（建売＋マンション）",
            }
            df_by_type = filter_df_multi(df_housing, [detail_code], list(type_codes.keys()), y_min, y_max)
            if not df_by_type.empty:
                df_by_type["type"] = df_by_type["indicator_code"].map(type_codes)
                type_mode = st.radio(
                    "表示形式",
                    ["積上棒（合計・構成）", "折れ線（比較）"],
                    index=0,
                    horizontal=True,
                    key="starts_type_mode",
                )
                cmap_type = {
                    "持家（注文住宅）": "#1E3A5F",
                    "貸家（アパート等）": "#0D9488",
                    "分譲住宅（建売＋マンション）": "#D97706",
                }
                if type_mode == "積上棒（合計・構成）":
                    fig_type = px.bar(
                        df_by_type.sort_values("year"),
                        x="year", y="value", color="type",
                        barmode="stack",
                        color_discrete_map=cmap_type,
                    )
                    fig_type.update_traces(
                        marker_line_width=0.5,
                        marker_line_color="#FFFFFF",
                        hovertemplate="%{fullData.name}：%{y:,.0f} 戸<extra></extra>",
                    )
                    apply_chart_style(fig_type, title=f"{detail_city}：利用関係別の着工戸数推移", y_title="戸数", height=370, barmode="stack")
                else:
                    fig_type = px.line(
                        df_by_type.sort_values("year"),
                        x="year", y="value", color="type",
                        markers=True,
                        color_discrete_map=cmap_type,
                    )
                    fig_type.update_traces(
                        line=dict(width=2.3),
                        marker=dict(size=5),
                        hovertemplate="%{fullData.name}：%{y:,.0f} 戸<extra></extra>",
                    )
                    apply_chart_style(fig_type, title=f"{detail_city}：利用関係別の着工戸数推移", y_title="戸数", height=370)
                fig_type.update_xaxes(type="category")
                st.plotly_chart(fig_type, use_container_width=True)

                pivot_type = df_by_type.pivot_table(
                    values="value", index="year", columns="type", aggfunc="first"
                ).sort_index(ascending=False)
                st.dataframe(pivot_type.style.format("{:,.0f}"), use_container_width=True)
                download_button(pivot_type, f"housing_starts_{detail_city}.csv")

        render_section_header("4. 領域別（貸家・持家・分譲）の市間推移比較")
        cmp_mode = st.radio(
            "市間比較のグラフ形式",
            ["折れ線（比較）", "積上棒（合計・構成）", "並列棒"],
            index=0,
            horizontal=True,
            key="starts_cmp_mode",
        )

        df_kashiya = filter_df(df_housing, selected_codes, "H1802", y_min, y_max)
        if not df_kashiya.empty:
            st.plotly_chart(
                make_multi_city_figure(df_kashiya, cmp_mode, "貸家（アパート・賃貸）着工戸数", unit_suffix="戸", height=350),
                use_container_width=True,
            )

        cmp_c1, cmp_c2 = st.columns(2)
        with cmp_c1:
            df_mochiya = filter_df(df_housing, selected_codes, "H1801", y_min, y_max)
            if not df_mochiya.empty:
                st.plotly_chart(
                    make_multi_city_figure(df_mochiya, cmp_mode, "持家（注文住宅）着工戸数", unit_suffix="戸", height=340),
                    use_container_width=True,
                )
        with cmp_c2:
            df_bunjou = filter_df(df_housing, selected_codes, "H1803", y_min, y_max)
            if not df_bunjou.empty:
                st.plotly_chart(
                    make_multi_city_figure(df_bunjou, cmp_mode, "分譲住宅（建売＋マンション）着工戸数", unit_suffix="戸", height=340),
                    use_container_width=True,
                )
    else:
        st.markdown(
            '<div class="notice-bar">住宅着工データが読み込まれていません。左サイドバーの「最新データを再読込」または「e-Stat APIから今すぐ更新」をお試しください。</div>',
            unsafe_allow_html=True,
        )


# ============================================================
# タブ5: ストック・空き家
# ============================================================

with tab5:
    if not df_housing.empty:
        render_section_header("1. 住宅ストック総数・空き家の推移", "総務省『住宅・土地統計調査』（5年周期）に基づく既存住宅と空き家の規模")
        show_guide(
            "総住宅数・空き家数",
            "5年周期の『住宅・土地統計調査』に基づく既存住宅の現存戸数および空き家数。",
            "新築着工が減ってもストック総数は増えており、リフォーム・買取再販・解体後分譲の市場規模を示します。",
            "空き家数が多い市は中古再販・解体後の土地仕入れ・リノベ事業の重点ターゲットです。",
        )

        stock_mode = st.radio(
            "グラフ形式",
            ["折れ線（比較）", "積上棒（合計・構成）", "並列棒"],
            index=0,
            horizontal=True,
            key="stock_chart_mode",
        )
        col_st1, col_st2 = st.columns(2)
        with col_st1:
            df_stock = filter_df(df_housing, selected_codes, "H1100", 1980, 2025)
            if not df_stock.empty:
                st.plotly_chart(make_multi_city_figure(df_stock, stock_mode, "総住宅数の推移", unit_suffix="戸", height=340), use_container_width=True)
        with col_st2:
            df_vacant = filter_df(df_housing, selected_codes, "H110202", 1980, 2025)
            if not df_vacant.empty:
                st.plotly_chart(make_multi_city_figure(df_vacant, stock_mode, "空き家数の推移", unit_suffix="戸", height=340), use_container_width=True)

        render_section_header("2. 木造 vs 非木造 住宅ストック")
        detail_city2 = st.selectbox("構造別内訳を表示する自治体", selected_cities, key="detail_city_stock")
        detail_code2 = CITY_NAMES.get(detail_city2, "")
        if detail_code2:
            struct_codes = {"H1501": "木造", "H1502": "非木造"}
            df_struct = filter_df_multi(df_housing, [detail_code2], list(struct_codes.keys()), 1980, 2025)
            if not df_struct.empty:
                df_struct["structure"] = df_struct["indicator_code"].map(struct_codes)
                fig_struct = px.bar(
                    df_struct.sort_values("year"),
                    x="year", y="value", color="structure",
                    barmode="stack",
                    color_discrete_map={"木造": "#1E3A5F", "非木造": "#94A3B8"},
                )
                fig_struct.update_traces(hovertemplate="%{fullData.name}：%{y:,.0f} 戸<extra></extra>")
                apply_chart_style(fig_struct, title=f"{detail_city2}：木造 / 非木造住宅数の推移", y_title="住宅数（戸）", height=350, barmode="stack")
                fig_struct.update_xaxes(type="category")
                st.plotly_chart(fig_struct, use_container_width=True)

        render_section_header("3. 建築時期別ストック量（リフォーム潜在市場）")
        show_guide(
            "建築時期別住宅数",
            "いつ建てられた住宅が現存しているかの内訳（住宅・土地統計調査）。",
            "築15〜20年＝外壁塗装・給湯器、築25〜35年＝水回り刷新、築40年以上＝耐震改修・建て替えの周期を迎えます。",
            "2000年以前（築25年以上）のストックが厚い自治体は、リフォーム販促・OB掘り起こしの最重点エリアです。",
        )
        detail_city3 = st.selectbox("築年数内訳を表示する自治体", selected_cities, key="detail_city_age")
        detail_code3 = CITY_NAMES.get(detail_city3, "")
        if detail_code3:
            age_codes_map = {
                "H1616": "〜1970年（築55年超）",
                "H1612": "1971〜1980年（旧耐震）",
                "H1613": "1981〜1990年",
                "H1619": "1991〜2000年",
                "H1620": "2001〜2005年",
                "H1622": "2006〜2010年",
                "H1624": "2011〜2015年",
                "H1626": "2016〜2020年",
                "H1627": "2021〜2023年",
            }
            df_build_age = filter_df_multi(df_housing, [detail_code3], list(age_codes_map.keys()), 1980, 2025)
            if not df_build_age.empty:
                df_build_age["year_int"] = df_build_age["year"].astype(int)
                latest = df_build_age["year_int"].max()
                df_build_latest = df_build_age[df_build_age["year_int"] == latest].copy()
                df_build_latest["period"] = df_build_latest["indicator_code"].map(age_codes_map)
                if not df_build_latest.empty:
                    period_order = list(age_codes_map.values())
                    df_build_latest["period"] = pd.Categorical(
                        df_build_latest["period"], categories=period_order, ordered=True
                    )
                    df_build_latest = df_build_latest.sort_values("period")
                    fig_age = px.bar(
                        df_build_latest,
                        x="period", y="value",
                        color_discrete_sequence=["#1E3A5F"],
                    )
                    fig_age.update_traces(hovertemplate="%{x}：%{y:,.0f} 戸<extra></extra>")
                    apply_chart_style(fig_age, title=f"{detail_city3}：建築時期別ストック量（{latest}年時点）", y_title="戸数", height=370, show_legend=False)
                    fig_age.update_xaxes(tickangle=-35)
                    st.plotly_chart(fig_age, use_container_width=True)
    else:
        st.markdown(
            '<div class="notice-bar">住宅ストックデータが読み込まれていません。左サイドバーの「最新データを再読込」をお試しください。</div>',
            unsafe_allow_html=True,
        )


# ============================================================
# タブ6: 補助金ナビ
# ============================================================

with tab6:
    render_section_header("補助金・助成金ナビ（国・愛知県・商圏11市）", "制度ごとの補助上限・対象要件・データ確認日・公式ページを一覧で検索")

    st.markdown(
        """
        <div class="notice-bar">
            <b>タイムラグに関するご注意：</b>補助金・助成金は年度予算上限や制度改定に伴い随時変更・終了します。
            実務・顧客提案の際は各制度の<b>データ確認日</b>をご確認の上、必ず<b>公式ページ</b>で最新の受付状況をご確認ください。
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not df_subsidies.empty:
        area_order_keys = [
            "全国", "愛知県",
            "安城市", "大府市", "岡崎市", "刈谷市", "高浜市",
            "知多市", "知立市", "東海市", "豊田市", "西尾市", "碧南市",
        ]
        area_display_options = [
            "すべて（全エリアの制度を表示）",
            "国（全国共通）",
            "愛知県",
            "安城市", "大府市", "岡崎市", "刈谷市", "高浜市",
            "知多市", "知立市", "東海市", "豊田市", "西尾市", "碧南市",
        ]

        f1, f2, f3 = st.columns([2.4, 2.0, 2.8])
        all_categories = ["すべて（全ジャンル）"] + sorted(df_subsidies["category"].unique().tolist())

        with f1:
            selected_sub_area = st.selectbox("対象エリア・自治体", area_display_options, index=0, key="sub_area_filter")
        with f2:
            selected_sub_cat = st.selectbox("支援ジャンル", all_categories, index=0, key="sub_cat_filter")
        with f3:
            search_kw = st.text_input("キーワード検索", placeholder="例：耐震、エコホーム、子育て、ZEH、解体", key="sub_search_kw")

        sub_filtered = df_subsidies.copy()
        if selected_sub_area == "国（全国共通）":
            sub_filtered = sub_filtered[sub_filtered["target_area"].isin(["全国", "国"])]
        elif selected_sub_area != "すべて（全エリアの制度を表示）":
            sub_filtered = sub_filtered[sub_filtered["target_area"] == selected_sub_area]

        if selected_sub_cat != "すべて（全ジャンル）":
            sub_filtered = sub_filtered[sub_filtered["category"] == selected_sub_cat]

        if search_kw:
            sub_filtered = sub_filtered[
                sub_filtered["name"].str.contains(search_kw, na=False)
                | sub_filtered["target_requirements"].str.contains(search_kw, na=False)
                | sub_filtered["note"].str.contains(search_kw, na=False)
            ]

        area_rank_map = {area: i for i, area in enumerate(area_order_keys)}
        sub_filtered["area_rank"] = sub_filtered["target_area"].map(lambda x: area_rank_map.get(x, 99))
        sub_filtered = sub_filtered.sort_values(by=["area_rank"]).reset_index(drop=True)

        st.caption(f"該当件数：{len(sub_filtered)} 件 / 全 {len(df_subsidies)} 件")

        if not sub_filtered.empty:
            for _, row in sub_filtered.iterrows():
                if row["level"] == "国":
                    badge_style = "background:#1E3A5F; color:#FFFFFF;"
                elif row["level"] == "愛知県":
                    badge_style = "background:#0F766E; color:#FFFFFF;"
                else:
                    badge_style = "background:#EFF6FF; color:#1E40AF; border:1px solid #BFDBFE;"

                st.markdown(
                    f"""
                    <div class="sub-card">
                        <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:10px;">
                            <div>
                                <span class="sub-badge" style="{badge_style}">{row['level']}（{row['target_area']}）</span>
                                <span class="sub-badge" style="background:#F1F5F9; color:#475569;">{row['category']}</span>
                                <div class="sub-title">{row['name']}</div>
                            </div>
                            <div class="sub-amount">{row['grant_amount']}</div>
                        </div>
                        <div class="sub-body"><b>対象・要件：</b>{row['target_requirements']}</div>
                        <div class="sub-note">備考：{row['note']}</div>
                        <div class="sub-footer">
                            <span>データ確認日：<b>{row['data_date']}</b></span>
                            <a class="sub-link" href="{row['official_url']}" target="_blank">公式ページを確認 ↗</a>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            export_cols = [c for c in sub_filtered.columns if c != "area_rank"]
            csv_sub_data = sub_filtered[export_cols].to_csv(index=False, encoding="utf-8-sig")
            safe_filename = selected_sub_area.split("（")[0]
            st.download_button(
                label="絞り込み結果をCSVダウンロード",
                data=csv_sub_data,
                file_name=f"subsidies_{safe_filename}.csv",
                mime="text/csv",
            )
        else:
            st.info("条件に一致する補助金・助成金が見つかりませんでした。")
    else:
        st.info("補助金データが登録されていません。")


# ============================================================
# タブ7: 指標解説
# ============================================================

with tab7:
    render_section_header("住宅・不動産マーケティング指標の読み解きガイド", "営業・設計・企画メンバーが社内会議で共通認識を持つためのリファレンス")

    st.markdown(
        """
        <div class="chart-card">
            <h4 style="margin:0 0 8px 0; color:#0F172A;">1. 人口・世帯構造</h4>
            <ul style="font-size:0.86rem; color:#334155; line-height:1.75; margin:0; padding-left:18px;">
                <li><b>総人口 vs 世帯数：</b>住宅需要の単位は「人」ではなく「世帯」です。人口減でも単身・核家族化で世帯数が増えていれば需要は維持されます。</li>
                <li><b>単独世帯 vs 核家族世帯：</b>単独世帯急増エリアは木造賃貸アパート（ワンルーム〜1LDK）、核家族世帯が多いエリアは注文・建売住宅の主戦場です。</li>
                <li><b>持ち家世帯 vs 民営借家世帯：</b>持ち家はリフォーム・建て替え対象、民営借家は新築一次取得の最有力見込み層です。</li>
            </ul>
        </div>
        <div class="chart-card">
            <h4 style="margin:0 0 8px 0; color:#0F172A;">2. 人口移動（転入・転出・差引）</h4>
            <ul style="font-size:0.86rem; color:#334155; line-height:1.75; margin:0; padding-left:18px;">
                <li><b>差引（純移動）＝ 流入（転入） − 流出（転出）：</b>プラスは他自治体から人が純流入している「流入超過」エリアです。</li>
                <li><b>相手自治体データ（OD）の活用：</b>転入元上位の市町村は展示場集客・チラシ・Web広告の優先配信エリア、転出先上位は競合比較・流出防止の重点検証エリアになります。</li>
                <li><b>重複防止ルール：</b>市区町村単位（名古屋市合算）表示では「愛知県」等の都道府県計と名古屋市16区を除外し、二重カウントを防いでいます。</li>
            </ul>
        </div>
        <div class="chart-card">
            <h4 style="margin:0 0 8px 0; color:#0F172A;">3. 住宅着工統計（利用関係別）</h4>
            <table style="width:100%; border-collapse:collapse; font-size:0.84rem; color:#334155; margin-top:6px;">
                <thead>
                    <tr style="background:#F1F5F9; border-bottom:1px solid #CBD5E1; text-align:left;">
                        <th style="padding:8px 10px;">統計用語</th>
                        <th style="padding:8px 10px;">業界での位置付け</th>
                        <th style="padding:8px 10px;">事業戦略上の意味</th>
                    </tr>
                </thead>
                <tbody>
                    <tr style="border-bottom:1px solid #E2E8F0;">
                        <td style="padding:8px 10px; font-weight:600;">持家</td>
                        <td style="padding:8px 10px;">注文住宅</td>
                        <td style="padding:8px 10px;">施主が居住目的で建築。土地持ち層・建て替え層が多く、顧客単価が高い主力領域。</td>
                    </tr>
                    <tr style="border-bottom:1px solid #E2E8F0;">
                        <td style="padding:8px 10px; font-weight:600;">貸家</td>
                        <td style="padding:8px 10px;">アパート・賃貸住宅</td>
                        <td style="padding:8px 10px;">木造賃貸アパート等の市場規模。相続税対策・遊休地活用の営業ターゲット。</td>
                    </tr>
                    <tr>
                        <td style="padding:8px 10px; font-weight:600;">分譲住宅</td>
                        <td style="padding:8px 10px;">建売一戸建て＋分譲マンション</td>
                        <td style="padding:8px 10px;">両者の合算値。土地価格上昇時に注文から建売へ流れる需要の受け皿を把握。</td>
                    </tr>
                </tbody>
            </table>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# フッター
# ============================================================

st.markdown(
    f"""
    <div style="margin-top:32px; padding-top:14px; border-top:1px solid #E2E8F0;
                display:flex; justify-content:space-between; flex-wrap:wrap; gap:8px;
                color:#64748B; font-size:0.76rem;">
        <span>商圏エリア分析ダッシュボード v{APP_VERSION}（愛知県11市）</span>
        <span>
            出典：<a href="https://www.e-stat.go.jp/" target="_blank" style="color:#475569;">e-Stat（政府統計の総合窓口）</a>
            ・社会・人口統計体系 / 建築着工統計調査 / 住民基本台帳人口移動報告 / 各省庁・自治体公表資料
        </span>
    </div>
    """,
    unsafe_allow_html=True,
)
