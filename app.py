import json
import math
from datetime import datetime, date, time as dt_time, timedelta
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ==============================================================================
# 1. PAGE CONFIGURATION & METADATA
# ==============================================================================
st.set_page_config(
    page_title="Train Delay AI | Indian Railways Delay Predictor",
    page_icon="🚆",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom High-End CSS Design
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    /* Hero Banner Gradient */
    .hero-container {
        background: radial-gradient(circle at 10% 20%, rgba(30, 58, 138, 0.45) 0%, rgba(15, 23, 42, 0.95) 90%);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 28px 32px;
        margin-bottom: 24px;
        box-shadow: 0 10px 30px -10px rgba(0, 0, 0, 0.5);
    }
    .hero-title {
        font-size: 2.2rem;
        font-weight: 800;
        letter-spacing: -0.03em;
        background: linear-gradient(135deg, #60A5FA 0%, #E2E8F0 60%, #F59E0B 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 8px;
    }
    .hero-subtitle {
        font-size: 1.05rem;
        color: #94A3B8;
        font-weight: 400;
        margin-bottom: 16px;
    }
    .pill-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 0.8rem;
        font-weight: 600;
        letter-spacing: 0.02em;
        background: rgba(59, 130, 246, 0.15);
        color: #93C5FD;
        border: 1px solid rgba(59, 130, 246, 0.3);
        margin-right: 8px;
    }

    /* Metric Cards */
    .metric-card {
        background: rgba(30, 41, 59, 0.7);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 14px;
        padding: 20px;
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .metric-card:hover {
        transform: translateY(-2px);
        border-color: rgba(96, 165, 250, 0.4);
    }
    .metric-label {
        font-size: 0.82rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #94A3B8;
        margin-bottom: 6px;
    }
    .metric-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #F8FAFC;
        font-family: 'JetBrains Mono', monospace;
    }
    .metric-delta {
        font-size: 0.82rem;
        font-weight: 500;
        margin-top: 4px;
    }

    /* Result Card Styles */
    .result-box {
        border-radius: 16px;
        padding: 28px;
        text-align: center;
        border: 1px solid rgba(255, 255, 255, 0.12);
        margin-top: 16px;
        box-shadow: 0 12px 35px -10px rgba(0, 0, 0, 0.6);
    }
    .delay-on-time {
        background: linear-gradient(145deg, rgba(16, 185, 129, 0.12), rgba(6, 78, 59, 0.3));
        border-color: rgba(16, 185, 129, 0.4);
    }
    .delay-slight {
        background: linear-gradient(145deg, rgba(245, 158, 11, 0.12), rgba(120, 53, 15, 0.3));
        border-color: rgba(245, 158, 11, 0.4);
    }
    .delay-moderate {
        background: linear-gradient(145deg, rgba(249, 115, 22, 0.14), rgba(154, 52, 18, 0.3));
        border-color: rgba(249, 115, 22, 0.4);
    }
    .delay-severe {
        background: linear-gradient(145deg, rgba(239, 68, 68, 0.15), rgba(127, 29, 29, 0.35));
        border-color: rgba(239, 68, 68, 0.4);
    }

    .delay-number {
        font-size: 3.2rem;
        font-weight: 800;
        font-family: 'JetBrains Mono', monospace;
        letter-spacing: -0.02em;
        line-height: 1.1;
    }
    .delay-status-badge {
        display: inline-block;
        padding: 6px 18px;
        border-radius: 20px;
        font-size: 0.95rem;
        font-weight: 700;
        margin-top: 10px;
        letter-spacing: 0.02em;
    }

    /* St. Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: rgba(15, 23, 42, 0.6);
        padding: 6px 8px;
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.05);
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 8px 18px;
        font-weight: 600;
        font-size: 0.92rem;
        color: #94A3B8;
    }
    .stTabs [aria-selected="true"] {
        background: rgba(59, 130, 246, 0.2) !important;
        color: #60A5FA !important;
        border: 1px solid rgba(59, 130, 246, 0.3) !important;
    }

    /* Custom Form Containers */
    .section-header {
        font-size: 1.25rem;
        font-weight: 700;
        color: #F1F5F9;
        margin-bottom: 16px;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ==============================================================================
# 2. CACHED MODEL & METADATA LOADER
# ==============================================================================
@st.cache_resource(show_spinner=False)
def load_artifacts():
    models_dir = Path("models")
    if not models_dir.exists():
        st.error("⚠️ Model artifacts directory 'models' not found! Please run train_and_save_artifacts.py first.")
        st.stop()

    try:
        lr = joblib.load(models_dir / "linear_regression.joblib")
        rf = joblib.load(models_dir / "random_forest.joblib")
        scaler = joblib.load(models_dir / "scaler.joblib")
        with open(models_dir / "metadata.json", "r", encoding="utf-8") as f:
            metadata = json.load(f)
        return lr, rf, scaler, metadata
    except Exception as e:
        st.error(f"Error loading model artifacts: {e}")
        st.stop()


lr_model, rf_model, scaler, metadata = load_artifacts()

feature_names = metadata["feature_names"]
routes_data = metadata["routes"]
train_catalog = metadata["train_info"]
analytics = metadata["analytics"]
top_features = metadata["top_features"]
model_metrics = metadata["metrics"]
kerala_holidays_set = set(metadata.get("kerala_holidays", []))

# Train name lookup dictionary
train_display_map = {
    int(t["train_no"]): f"{t['train_no']} — {t['train_name']} ({t['train_type']})"
    for t in train_catalog
}


# ==============================================================================
# 3. HELPER FUNCTIONS FOR FEATURE ENCODING & PREDICTION
# ==============================================================================
def is_kerala_holiday(dt: date) -> int:
    dt_str = dt.strftime("%d/%m/%Y")
    return 1 if dt_str in kerala_holidays_set else 0


def get_time_category(hour: int) -> str:
    if 4 <= hour <= 11:
        return "morning"
    elif 12 <= hour <= 15:
        return "noon"
    elif 16 <= hour <= 19:
        return "evening"
    else:
        return "night"


def build_feature_vector(
    train_no: int,
    train_type: str,
    seq: float,
    station_code: str,
    halts_here: float,
    platform: float,
    distance_km: float,
    previous_delay: float,
    previous_distance_diff: float,
    weekend_code: str,
    is_holiday: int,
    sch_arrival_hour: int,
    time_category: str,
) -> np.ndarray:
    """Creates the exact 168-dimensional scaled feature vector matching training."""
    raw_dict = {
        "train_no": train_no,
        "seq": min(seq, 350.0),
        "halts_here": halts_here,
        "platform": min(max(platform, 1.0), 10.0),
        "distance_km": distance_km if distance_km <= 2250 else 824.5,
        "previous_delay": previous_delay,
        "previous_distance_diff": previous_distance_diff,
        "is_holiday": is_holiday,
        "sch_arrival_hour": sch_arrival_hour,
    }

    # One-hot encoded dummy columns
    # 1. train_type (train_type_SUF is dropped if MEX)
    if f"train_type_{train_type}" in feature_names:
        raw_dict[f"train_type_{train_type}"] = 1

    # 2. station_code
    station_col = f"station_code_{station_code}"
    if station_col in feature_names:
        raw_dict[station_col] = 1

    # 3. weekend (day of week: Mon, Tue, Wed, Thu, Fri, Sat, Sun)
    # Notice pd.get_dummies dropped first alphabetical day
    weekend_col = f"weekend_{weekend_code}"
    if weekend_col in feature_names:
        raw_dict[weekend_col] = 1

    # 4. Time category (morning, noon, evening, night)
    time_col = f"Time_{time_category}"
    if time_col in feature_names:
        raw_dict[time_col] = 1

    # Construct complete aligned array
    row_vector = np.zeros(len(feature_names))
    for i, col in enumerate(feature_names):
        row_vector[i] = raw_dict.get(col, 0)

    # Scale with fitted StandardScaler
    scaled_vector = scaler.transform([row_vector])
    return scaled_vector


def predict_delay(model_choice: str, feature_vector: np.ndarray) -> float:
    if model_choice.startswith("Random Forest"):
        pred = rf_model.predict(feature_vector)[0]
    else:
        pred = lr_model.predict(feature_vector)[0]
    return float(pred)


def format_delay_time(minutes: float) -> str:
    abs_min = abs(minutes)
    h = int(abs_min // 60)
    m = int(round(abs_min % 60))
    sign = "+" if minutes >= 0 else "-"
    if h > 0:
        return f"{sign}{h}h {m}m"
    return f"{sign}{m} min"


def get_delay_severity(minutes: float):
    if minutes < 15:
        return {
            "class": "delay-on-time",
            "badge_color": "#10B981",
            "badge_bg": "rgba(16, 185, 129, 0.2)",
            "label": "🟢 On Time / Minimal Delay",
            "desc": "Train operates on nominal operational margin. Negligible passenger delay expected.",
        }
    elif 15 <= minutes < 45:
        return {
            "class": "delay-slight",
            "badge_color": "#F59E0B",
            "badge_bg": "rgba(245, 158, 11, 0.2)",
            "label": "🟡 Slight Delay",
            "desc": "Minor delay accumulated on route. Connection buffer recommended.",
        }
    elif 45 <= minutes < 90:
        return {
            "class": "delay-moderate",
            "badge_color": "#F97316",
            "badge_bg": "rgba(249, 115, 22, 0.2)",
            "label": "🟠 Moderate Delay",
            "desc": "Substantial cascading delay. Station platforms and subsequent stops may be held.",
        }
    else:
        return {
            "class": "delay-severe",
            "badge_color": "#EF4444",
            "badge_bg": "rgba(239, 68, 68, 0.2)",
            "label": "🔴 Severe Disruption",
            "desc": "Major delay cascade along the railway corridor. Significant schedule reset anticipated.",
        }


# ==============================================================================
# 4. SIDEBAR CONFIGURATION & CONTROLS
# ==============================================================================
with st.sidebar:
    st.image(
        "https://images.unsplash.com/photo-1532103054090-a33923a78320?w=600&auto=format&fit=crop&q=80",
        caption="Indian Railways AI Operational System",
        use_container_width=True,
    )
    st.markdown("### ⚙️ Engine Settings")

    selected_model_name = st.selectbox(
        "Prediction Engine",
        [
            f"Random Forest Regressor (R²={model_metrics['Random Forest Regressor']['r2']:.3f}, MAE={model_metrics['Random Forest Regressor']['mae']:.1f}m)",
            f"Linear Regression (R²={model_metrics['Linear Regression']['r2']:.3f}, MAE={model_metrics['Linear Regression']['mae']:.1f}m)",
        ],
        index=0,
        help="Random Forest achieves state-of-the-art non-linear delay propagation accuracy (~80% R²). Linear Regression serves as a rapid baseline.",
    )

    st.markdown("---")
    st.markdown("### 📈 Model Benchmarks")
    c1, c2 = st.columns(2)
    with c1:
        st.metric(
            label="RF R² Score",
            value=f"{model_metrics['Random Forest Regressor']['r2']:.3f}",
            delta="+0.186 vs LR",
        )
        st.metric(
            label="RF MAE",
            value=f"{model_metrics['Random Forest Regressor']['mae']:.1f}m",
            delta="-4.8m error",
            delta_color="inverse",
        )
    with c2:
        st.metric(
            label="LR R² Score",
            value=f"{model_metrics['Linear Regression']['r2']:.3f}",
        )
        st.metric(
            label="LR MAE",
            value=f"{model_metrics['Linear Regression']['mae']:.1f}m",
        )

    st.markdown("---")
    st.markdown("### 🗂️ Dataset Footprint")
    st.caption("• **197,945** Validated Train Trip Records")
    st.caption("• **168** Transformed ML Features")
    st.caption("• **150** Railway Interchanges & Stations")
    st.caption(f"• **Last Trained**: `{metadata.get('trained_at', 'Recent')}`")

    st.markdown("---")
    st.info("💡 **Pair Programming Tip**: Select a train in Tab 1, pick any target station on its route, and simulate delay impact downstream in Tab 2!")


# ==============================================================================
# 5. HEADER BANNER
# ==============================================================================
st.markdown(
    """
    <div class="hero-container">
        <div class="pill-badge">⚡ MACHINE LEARNING ENGINE</div>
        <div class="pill-badge" style="background: rgba(16, 185, 129, 0.15); color: #6EE7B7; border-color: rgba(16, 185, 129, 0.3);">🟢 LIVE SYSTEM</div>
        <div class="hero-title">Indian Railway Train Delay Prediction</div>
        <div class="hero-subtitle">
            Real-time machine learning framework forecasting train arrival delays based on historical network momentum,
            station dwell dynamics, platform congestion, time-of-day traffic, and holiday patterns.
        </div>
        <div>
            <span class="pill-badge">🚄 5 Major Corridors</span>
            <span class="pill-badge">📍 150 Station Stops</span>
            <span class="pill-badge">🎯 R² = 0.801 Accuracy</span>
            <span class="pill-badge">⏱️ MAE: 8.5 Minutes</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ==============================================================================
# 6. TAB NAVIGATION
# ==============================================================================
tab_predict, tab_simulator, tab_analytics, tab_explain, tab_batch = st.tabs(
    [
        "🔮 Live Delay Predictor",
        "🗺️ Route Journey Simulator",
        "📊 Network Delay Analytics",
        "🧠 Model Evaluation & Drivers",
        "📋 Batch Prediction & CSV",
    ]
)


# ==============================================================================
# TAB 1: LIVE DELAY PREDICTOR
# ==============================================================================
with tab_predict:
    st.markdown("<div class='section-header'>🚅 Train & Station Selection</div>", unsafe_allow_html=True)

    col_t1, col_t2 = st.columns([1, 1])

    with col_t1:
        chosen_train_no = st.selectbox(
            "Select Train Route",
            options=list(train_display_map.keys()),
            format_func=lambda x: train_display_map[x],
            index=0,
            help="Select one of the 5 tracked long-distance Superfast/Express trains.",
        )

    # Extract stations on selected route
    route_obj = routes_data.get(str(chosen_train_no), {})
    train_name = route_obj.get("train_name", "Train")
    train_type = route_obj.get("train_type", "SUF")
    station_list = route_obj.get("stations", [])

    if not station_list:
        st.warning("No station route data found for this train.")
        st.stop()

    station_dict_by_code = {s["station_code"]: s for s in station_list}
    station_options = [s["station_code"] for s in station_list]

    with col_t2:
        default_idx = min(len(station_options) // 2, len(station_options) - 1)
        chosen_station_code = st.selectbox(
            f"Select Target Station (Route: {len(station_options)} Stations)",
            options=station_options,
            index=default_idx,
            help="Stations are ordered sequentially from origin to destination along the railway line.",
        )

    current_station_meta = station_dict_by_code[chosen_station_code]

    # Display station quick badges
    b1, b2, b3, b4 = st.columns(4)
    with b1:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">Stop Sequence</div>
                <div class="metric-value">#{current_station_meta['seq']}</div>
                <div class="metric-delta" style="color: #60A5FA;">Out of {len(station_options)} stops</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with b2:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">Distance from Origin</div>
                <div class="metric-value">{current_station_meta['distance_km']} km</div>
                <div class="metric-delta" style="color: #94A3B8;">Cumulative route track</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with b3:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">Historical Avg Delay</div>
                <div class="metric-value">{current_station_meta['delay_mean']}m</div>
                <div class="metric-delta" style="color: {'#10B981' if current_station_meta['delay_mean'] < 20 else '#F59E0B'};">Median: {current_station_meta['delay_median']}m</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with b4:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">Standard Platform</div>
                <div class="metric-value">Plat {current_station_meta['platform']}</div>
                <div class="metric-delta" style="color: #94A3B8;">Halt: {'Yes' if current_station_meta['halts_here'] == 1 else 'No'}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<br><div class='section-header'>⏱️ Operational Journey Conditions</div>", unsafe_allow_html=True)

    c_op1, c_op2, c_op3 = st.columns([1.2, 1, 1])

    with c_op1:
        st.markdown("**Previous Station Arrival Delay (Minutes)**")
        st.caption("Delay carrying over from the preceding stop is the single most predictive factor (71.7% feature importance).")
        prev_delay_input = st.slider(
            "Previous Delay (min)",
            min_value=0,
            max_value=300,
            value=int(current_station_meta.get("delay_median", 15)),
            step=1,
            help="Minutes behind schedule when arriving at the previous station.",
        )

        preset_cols = st.columns(4)
        if preset_cols[0].button("On-Time (0m)"):
            prev_delay_input = 0
        if preset_cols[1].button("Minor (15m)"):
            prev_delay_input = 15
        if preset_cols[2].button("Medium (45m)"):
            prev_delay_input = 45
        if preset_cols[3].button("Severe (90m)"):
            prev_delay_input = 90

    with c_op2:
        # Distance diff to previous station
        curr_seq_idx = station_options.index(chosen_station_code)
        if curr_seq_idx > 0:
            prev_stn_meta = station_dict_by_code[station_options[curr_seq_idx - 1]]
            auto_dist_diff = prev_stn_meta["distance_km"] - current_station_meta["distance_km"]
        else:
            auto_dist_diff = 0.0

        prev_distance_diff = st.number_input(
            "Prev Distance Diff (km)",
            value=float(auto_dist_diff),
            step=1.0,
            help="Distance difference relative to previous station (negative indicates forward motion from origin). Auto-populated from timetable.",
        )

        platform_input = st.number_input(
            "Platform Number",
            min_value=1,
            max_value=10,
            value=int(current_station_meta.get("platform", 1)),
            step=1,
            help="Platform designated for train arrival (1 to 10).",
        )

    with c_op3:
        journey_date = st.date_input("Scheduled Date of Arrival", value=date.today())
        journey_time = st.time_input("Scheduled Arrival Time", value=dt_time(14, 30))

        # Computed temporal attributes
        weekday_name = journey_date.strftime("%a")  # e.g., 'Mon'
        sch_hour = journey_time.hour
        time_cat = get_time_category(sch_hour)
        holiday_flag = is_kerala_holiday(journey_date)

        st.markdown(
            f"""
            <div style="font-size: 0.85rem; background: rgba(15, 23, 42, 0.5); padding: 10px; border-radius: 8px; border: 1px solid rgba(255, 255, 255, 0.05);">
                <div>📅 <b>Weekday:</b> {weekday_name}</div>
                <div>🕒 <b>Time Slot:</b> {time_cat.capitalize()} ({sch_hour}:00 hrs)</div>
                <div>🎉 <b>Holiday Status:</b> {'🔴 Kerala Public Holiday' if holiday_flag else '🟢 Standard Operational Day'}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # PREDICT BUTTON & INFERENCE
    st.markdown("<br>", unsafe_allow_html=True)
    predict_btn = st.button("🚀 Calculate Delay Prediction", type="primary", use_container_width=True)

    # Compute prediction
    feat_vec = build_feature_vector(
        train_no=chosen_train_no,
        train_type=train_type,
        seq=float(current_station_meta["seq"]),
        station_code=chosen_station_code,
        halts_here=float(current_station_meta.get("halts_here", 1)),
        platform=float(platform_input),
        distance_km=float(current_station_meta["distance_km"]),
        previous_delay=float(prev_delay_input),
        previous_distance_diff=float(prev_distance_diff),
        weekend_code=weekday_name,
        is_holiday=holiday_flag,
        sch_arrival_hour=sch_hour,
        time_category=time_cat,
    )

    predicted_minutes = predict_delay(selected_model_name, feat_vec)
    # Clip negative unreasonable values
    predicted_minutes = max(predicted_minutes, 0.0)

    # Estimated arrival calculation
    scheduled_dt = datetime.combine(journey_date, journey_time)
    estimated_actual_dt = scheduled_dt + timedelta(minutes=round(predicted_minutes))
    severity = get_delay_severity(predicted_minutes)

    st.markdown(
        f"""
        <div class="result-box {severity['class']}">
            <div style="font-size: 0.9rem; text-transform: uppercase; letter-spacing: 0.08em; color: #94A3B8;">
                Predicted Arrival Delay at Station <b>{chosen_station_code}</b>
            </div>
            <div class="delay-number" style="color: {severity['badge_color']};">
                {predicted_minutes:.1f} <span style="font-size: 1.6rem; font-weight: 500;">min</span>
            </div>
            <div class="delay-status-badge" style="background: {severity['badge_bg']}; color: {severity['badge_color']};">
                {severity['label']} ({format_delay_time(predicted_minutes)})
            </div>
            <div style="font-size: 0.95rem; color: #CBD5E1; margin-top: 14px; max-width: 600px; margin-left: auto; margin-right: auto;">
                {severity['desc']}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Arrival time comparison cards
    st.markdown("<br>", unsafe_allow_html=True)
    res_c1, res_c2, res_c3 = st.columns(3)
    with res_c1:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">Scheduled Arrival</div>
                <div class="metric-value">{scheduled_dt.strftime('%H:%M')}</div>
                <div class="metric-delta" style="color: #94A3B8;">{scheduled_dt.strftime('%d %b %Y (%a)')}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with res_c2:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">Predicted Actual Arrival</div>
                <div class="metric-value" style="color: {severity['badge_color']};">{estimated_actual_dt.strftime('%H:%M')}</div>
                <div class="metric-delta" style="color: {severity['badge_color']};">{estimated_actual_dt.strftime('%d %b %Y (%a)')}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with res_c3:
        delta_vs_prev = predicted_minutes - prev_delay_input
        delta_str = f"+{delta_vs_prev:.1f}m accumulated" if delta_vs_prev >= 0 else f"{delta_vs_prev:.1f}m recovered"
        delta_color = "#EF4444" if delta_vs_prev > 0 else "#10B981"
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">Delay Variance vs Prior Stop</div>
                <div class="metric-value" style="color: {delta_color};">{delta_vs_prev:+.1f}m</div>
                <div class="metric-delta" style="color: {delta_color};">{delta_str}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ==============================================================================
# TAB 2: ROUTE JOURNEY SIMULATOR
# ==============================================================================
with tab_simulator:
    st.markdown("<div class='section-header'>🗺️ Whole-Journey Delay Propagation Simulator</div>", unsafe_allow_html=True)
    st.markdown(
        "Simulate how an initial delay or departure disruption propagates stop-by-stop across the entire railway corridor. "
        "The model dynamically recalculates each station's arrival based on upstream cumulative delay and local station dwell characteristics."
    )

    sim_col1, sim_col2 = st.columns([1, 1])
    with sim_col1:
        sim_train_no = st.selectbox(
            "Select Route to Simulate",
            options=list(train_display_map.keys()),
            format_func=lambda x: train_display_map[x],
            key="sim_train_select",
        )
    with sim_col2:
        sim_initial_delay = st.slider(
            "Initial Delay at Departure / Stop 1 (Minutes)",
            min_value=0,
            max_value=180,
            value=25,
            step=5,
            help="Simulated delay at the first station or route origin.",
        )

    sim_stations = routes_data.get(str(sim_train_no), {}).get("stations", [])
    if not sim_stations:
        st.info("No route stations available for this train.")
    else:
        # Run sequential simulation
        sim_results = []
        running_delay = float(sim_initial_delay)
        base_date = date.today()
        base_time = dt_time(8, 0)
        curr_dt = datetime.combine(base_date, base_time)

        for idx, stn in enumerate(sim_stations):
            stn_code = stn["station_code"]
            dist_km = float(stn["distance_km"])
            seq_num = float(stn["seq"])
            plat = float(stn["platform"])
            halts = float(stn["halts_here"])

            if idx > 0:
                prev_dist = float(sim_stations[idx - 1]["distance_km"])
                prev_diff = prev_dist - dist_km
            else:
                prev_diff = 0.0

            # Approximate travel time (avg 60 km/h)
            if idx > 0:
                hop_dist = abs(dist_km - float(sim_stations[idx - 1]["distance_km"]))
                hop_minutes = max(int((hop_dist / 65.0) * 60), 5)
                curr_dt += timedelta(minutes=hop_minutes)

            stn_hour = curr_dt.hour
            stn_time_cat = get_time_category(stn_hour)
            stn_weekday = curr_dt.strftime("%a")

            if idx == 0:
                pred_stn_delay = running_delay
            else:
                f_vec = build_feature_vector(
                    train_no=sim_train_no,
                    train_type=routes_data[str(sim_train_no)]["train_type"],
                    seq=seq_num,
                    station_code=stn_code,
                    halts_here=halts,
                    platform=plat,
                    distance_km=dist_km,
                    previous_delay=running_delay,
                    previous_distance_diff=prev_diff,
                    weekend_code=stn_weekday,
                    is_holiday=is_kerala_holiday(curr_dt.date()),
                    sch_arrival_hour=stn_hour,
                    time_category=stn_time_cat,
                )
                pred_stn_delay = max(predict_delay(selected_model_name, f_vec), 0.0)
                running_delay = pred_stn_delay

            sim_results.append({
                "Seq": int(seq_num),
                "Station": stn_code,
                "Distance (km)": dist_km,
                "Scheduled Arrival": curr_dt.strftime("%H:%M"),
                "Predicted Delay (min)": round(pred_stn_delay, 1),
                "Actual Est Arrival": (curr_dt + timedelta(minutes=round(pred_stn_delay))).strftime("%H:%M"),
                "Status": "🟢 On-Time" if pred_stn_delay < 15 else ("🟡 Slight" if pred_stn_delay < 45 else ("🟠 Moderate" if pred_stn_delay < 90 else "🔴 Severe"))
            })

        sim_df = pd.DataFrame(sim_results)

        # Plotly Interactive Route Chart
        fig = go.Figure()

        # Add line for predicted delay
        fig.add_trace(
            go.Scatter(
                x=sim_df["Station"],
                y=sim_df["Predicted Delay (min)"],
                mode="lines+markers",
                name="Predicted Delay (min)",
                line=dict(color="#3B82F6", width=3),
                marker=dict(
                    size=8,
                    color=sim_df["Predicted Delay (min)"],
                    colorscale=[[0, "#10B981"], [0.2, "#F59E0B"], [0.5, "#F97316"], [1.0, "#EF4444"]],
                    showscale=True,
                    colorbar=dict(title="Delay (min)")
                ),
                hovertemplate="<b>%{x}</b><br>Stop #%{customdata[0]}<br>Distance: %{customdata[1]} km<br>Scheduled: %{customdata[2]}<br>Predicted Delay: <b>%{y} min</b><br>Actual Arrival: %{customdata[3]}<extra></extra>",
                customdata=sim_df[["Seq", "Distance (km)", "Scheduled Arrival", "Actual Est Arrival"]].values,
            )
        )

        fig.update_layout(
            title=f"<b>Delay Progression Profile: {train_display_map[sim_train_no]}</b> (Initial Delay = {sim_initial_delay}m)",
            xaxis_title="Railway Stations (Route Sequence)",
            yaxis_title="Delay in Minutes",
            template="plotly_dark",
            paper_bgcolor="rgba(15, 23, 42, 0.4)",
            plot_bgcolor="rgba(15, 23, 42, 0.4)",
            height=440,
            margin=dict(l=40, r=40, t=60, b=40),
            hovermode="x unified",
        )

        st.plotly_chart(fig, use_container_width=True)

        # Detailed Journey Table
        with st.expander("📄 View Detailed Route Stop-by-Stop Table", expanded=False):
            st.dataframe(sim_df, use_container_width=True, hide_index=True)


# ==============================================================================
# TAB 3: NETWORK DELAY ANALYTICS
# ==============================================================================
with tab_analytics:
    st.markdown("<div class='section-header'>📊 Historical Railway Delay Patterns & Insights</div>", unsafe_allow_html=True)
    st.markdown("Insights mined from 197,945 authenticated Indian Railways trip logs in the training corpus.")

    row1_c1, row1_c2 = st.columns(2)

    with row1_c1:
        # Delays by Time of Day
        time_data = analytics.get("by_time", {})
        time_df = pd.DataFrame([
            {"Time Category": k.capitalize(), "Mean Delay (min)": v["mean"], "Median Delay (min)": v["median"], "Trips": v["count"]}
            for k, v in time_data.items()
        ]).sort_values("Mean Delay (min)", ascending=False)

        fig_time = px.bar(
            time_df,
            x="Time Category",
            y="Mean Delay (min)",
            color="Mean Delay (min)",
            color_continuous_scale="Viridis",
            title="<b>Average Delay by Time of Day</b>",
            text="Mean Delay (min)",
            template="plotly_dark",
        )
        fig_time.update_layout(paper_bgcolor="rgba(15,23,42,0.4)", plot_bgcolor="rgba(15,23,42,0.4)", height=360)
        fig_time.update_traces(texttemplate="%{text:.1f}m", textposition="outside")
        st.plotly_chart(fig_time, use_container_width=True)

    with row1_c2:
        # Delays by Train Corridor
        train_data = analytics.get("by_train", {})
        train_stats = []
        for t_code_str, t_metrics in train_data.items():
            t_no_int = int(t_code_str)
            label = train_display_map.get(t_no_int, str(t_no_int))
            train_stats.append({
                "Train": label.split("—")[1].split("(")[0].strip() if "—" in label else label,
                "Train No": t_no_int,
                "Mean Delay (min)": t_metrics["mean"],
                "Trips": t_metrics["count"]
            })
        train_df = pd.DataFrame(train_stats).sort_values("Mean Delay (min)", ascending=False)

        fig_train = px.bar(
            train_df,
            x="Train",
            y="Mean Delay (min)",
            color="Mean Delay (min)",
            color_continuous_scale="Plasma",
            title="<b>Average Delay across Tracked Express Routes</b>",
            text="Mean Delay (min)",
            template="plotly_dark",
        )
        fig_train.update_layout(paper_bgcolor="rgba(15,23,42,0.4)", plot_bgcolor="rgba(15,23,42,0.4)", height=360)
        fig_train.update_traces(texttemplate="%{text:.1f}m", textposition="outside")
        st.plotly_chart(fig_train, use_container_width=True)

    row2_c1, row2_c2 = st.columns(2)

    with row2_c1:
        # Top Delayed Stations
        stn_top_data = analytics.get("top_delayed_stations", {})
        top_stn_df = pd.DataFrame([
            {"Station Code": k, "Mean Delay (min)": v["mean"], "Samples": v["count"]}
            for k, v in stn_top_data.items()
        ]).sort_values("Mean Delay (min)", ascending=True).tail(12)

        fig_stn = px.bar(
            top_stn_df,
            y="Station Code",
            x="Mean Delay (min)",
            orientation="h",
            color="Mean Delay (min)",
            color_continuous_scale="Reds",
            title="<b>Top Bottleneck Railway Stations (Highest Avg Delays)</b>",
            text="Mean Delay (min)",
            template="plotly_dark",
        )
        fig_stn.update_layout(paper_bgcolor="rgba(15,23,42,0.4)", plot_bgcolor="rgba(15,23,42,0.4)", height=380)
        fig_stn.update_traces(texttemplate="%{text:.1f}m", textposition="outside")
        st.plotly_chart(fig_stn, use_container_width=True)

    with row2_c2:
        # Day of Week & Holiday Effects
        wk_data = analytics.get("by_weekend", {})
        day_order = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        wk_df = pd.DataFrame([
            {"Day": k, "Mean Delay (min)": v["mean"]}
            for k, v in wk_data.items()
        ])
        wk_df["Day"] = pd.Categorical(wk_df["Day"], categories=day_order, ordered=True)
        wk_df = wk_df.sort_values("Day")

        fig_wk = px.line(
            wk_df,
            x="Day",
            y="Mean Delay (min)",
            markers=True,
            title="<b>Weekly Delay Variance (Day of Week Rhythm)</b>",
            template="plotly_dark",
        )
        fig_wk.update_traces(line=dict(color="#10B981", width=3), marker=dict(size=10, color="#6EE7B7"))
        fig_wk.update_layout(paper_bgcolor="rgba(15,23,42,0.4)", plot_bgcolor="rgba(15,23,42,0.4)", height=380)
        st.plotly_chart(fig_wk, use_container_width=True)


# ==============================================================================
# TAB 4: MODEL EVALUATION & EXPLAINABILITY
# ==============================================================================
with tab_explain:
    st.markdown("<div class='section-header'>🧠 Model Architecture & Explainability</div>", unsafe_allow_html=True)

    me_c1, me_c2 = st.columns([1.2, 1])

    with me_c1:
        st.markdown("### 🏆 Algorithm Benchmarks on Test Partition (30%)")
        comp_df = pd.DataFrame([
            {
                "Model": "Random Forest Regressor (40 Trees)",
                "R² Score": f"{model_metrics['Random Forest Regressor']['r2']:.4f}",
                "MAE (min)": f"{model_metrics['Random Forest Regressor']['mae']:.2f}",
                "RMSE (min)": f"{model_metrics['Random Forest Regressor']['rmse']:.2f}",
                "Architecture": "Non-linear Ensemble with Feature Sampling"
            },
            {
                "Model": "Linear Regression (Standardized)",
                "R² Score": f"{model_metrics['Linear Regression']['r2']:.4f}",
                "MAE (min)": f"{model_metrics['Linear Regression']['mae']:.2f}",
                "RMSE (min)": f"{model_metrics['Linear Regression']['rmse']:.2f}",
                "Architecture": "Parametric OLS Linear Baseline"
            }
        ])
        st.dataframe(comp_df, use_container_width=True, hide_index=True)

        st.markdown(
            """
            #### 🛠️ Machine Learning Engineering Highlights:
            1. **Sequential Lag Features**: Creating `previous_delay` by grouping along each train journey and shifting sequential stops captures **71.7%** of delay variance.
            2. **Spatial Distance Differential**: Computing `previous_distance_diff` models the inter-station track clearance time.
            3. **Multi-Year Regional Calendar**: Incorporates 2020–2025 Kerala official holiday lists to catch holiday surges.
            4. **Platform Normalization**: Handles Devanagari numerals (०-९), platform letter suffixes (1A, 3A), and caps invalid outliers.
            5. **Temporal Binning**: Parses hour from scheduled arrival time into distinct operational regimes (`morning`, `noon`, `evening`, `night`).
            """
        )

    with me_c2:
        st.markdown("### 🔍 Top Delay Feature Importances (Random Forest)")
        feat_df = pd.DataFrame(top_features[:10])
        feat_df["importance_pct"] = (feat_df["importance"] * 100).round(2)

        fig_imp = px.bar(
            feat_df.iloc[::-1],
            y="feature",
            x="importance_pct",
            orientation="h",
            text="importance_pct",
            color="importance_pct",
            color_continuous_scale="Blues",
            template="plotly_dark",
            labels={"importance_pct": "Importance (%)", "feature": "Feature"},
        )
        fig_imp.update_layout(paper_bgcolor="rgba(15,23,42,0.4)", plot_bgcolor="rgba(15,23,42,0.4)", height=420)
        fig_imp.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        st.plotly_chart(fig_imp, use_container_width=True)


# ==============================================================================
# TAB 5: BATCH PREDICTION & CSV UPLOAD
# ==============================================================================
with tab_batch:
    st.markdown("<div class='section-header'>📋 Batch Prediction & Operational CSV Processing</div>", unsafe_allow_html=True)
    st.markdown("Upload multiple railway operational logs or test using our instant sample dataset.")

    sample_batch_data = pd.DataFrame([
        {"train_no": 12617, "train_type": "SUF", "seq": 15, "station_code": "CLT", "halts_here": 1, "platform": 1, "distance_km": 140.0, "previous_delay": 12.0, "previous_distance_diff": -45.0, "weekend": "Mon", "is_holiday": 0, "sch_arrival_hour": 10, "Time": "morning"},
        {"train_no": 12625, "train_type": "SUF", "seq": 32, "station_code": "TCR", "halts_here": 1, "platform": 2, "distance_km": 280.0, "previous_delay": 35.0, "previous_distance_diff": -60.0, "weekend": "Fri", "is_holiday": 0, "sch_arrival_hour": 16, "Time": "evening"},
        {"train_no": 16346, "train_type": "MEX", "seq": 22, "station_code": "ERN", "halts_here": 1, "platform": 3, "distance_km": 210.0, "previous_delay": 5.0, "previous_distance_diff": -30.0, "weekend": "Sun", "is_holiday": 1, "sch_arrival_hour": 21, "Time": "night"},
        {"train_no": 12623, "train_type": "SUF", "seq": 45, "station_code": "TVC", "halts_here": 1, "platform": 1, "distance_km": 490.0, "previous_delay": 50.0, "previous_distance_diff": -40.0, "weekend": "Wed", "is_holiday": 0, "sch_arrival_hour": 7, "Time": "morning"},
        {"train_no": 16649, "train_type": "MEX", "seq": 18, "station_code": "SRR", "halts_here": 1, "platform": 4, "distance_km": 185.0, "previous_delay": 0.0, "previous_distance_diff": -35.0, "weekend": "Sat", "is_holiday": 0, "sch_arrival_hour": 13, "Time": "noon"},
    ])

    uploaded_file = st.file_uploader("Upload CSV file with journey records", type=["csv"])

    if uploaded_file is not None:
        batch_df = pd.read_csv(uploaded_file)
        st.success(f"Uploaded {len(batch_df)} records successfully!")
    else:
        st.info("Showing test demonstration batch below. You can also upload your own CSV file above.")
        batch_df = sample_batch_data.copy()

    st.write("Input Data Preview:")
    st.dataframe(batch_df.head(10), use_container_width=True)

    if st.button("⚡ Run Batch Predictions", type="primary"):
        preds = []
        for _, row in batch_df.iterrows():
            f_vec = build_feature_vector(
                train_no=int(row["train_no"]),
                train_type=str(row["train_type"]),
                seq=float(row["seq"]),
                station_code=str(row["station_code"]),
                halts_here=float(row.get("halts_here", 1)),
                platform=float(row.get("platform", 1)),
                distance_km=float(row.get("distance_km", 100)),
                previous_delay=float(row.get("previous_delay", 0)),
                previous_distance_diff=float(row.get("previous_distance_diff", 0)),
                weekend_code=str(row.get("weekend", "Mon")),
                is_holiday=int(row.get("is_holiday", 0)),
                sch_arrival_hour=int(row.get("sch_arrival_hour", 12)),
                time_category=str(row.get("Time", "morning")),
            )
            p = max(predict_delay(selected_model_name, f_vec), 0.0)
            preds.append(round(p, 1))

        output_df = batch_df.copy()
        output_df["Predicted_Delay_Min"] = preds
        output_df["Severity_Classification"] = [
            "On-Time" if p < 15 else ("Slight" if p < 45 else ("Moderate" if p < 90 else "Severe"))
            for p in preds
        ]

        st.success("Batch predictions completed!")
        st.dataframe(output_df, use_container_width=True)

        csv_download = output_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Download Predictions CSV",
            data=csv_download,
            file_name="railway_delay_predictions.csv",
            mime="text/csv",
        )

# ==============================================================================
# FOOTER
# ==============================================================================
st.markdown("---")
st.markdown(
    """
    <div style="text-align: center; color: #64748B; font-size: 0.85rem; padding: 12px 0;">
        Train Delay Prediction System • Indian Railways ML Project • Built with Streamlit, Scikit-Learn & Plotly
    </div>
    """,
    unsafe_allow_html=True,
)
