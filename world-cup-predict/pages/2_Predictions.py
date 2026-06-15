"""
World Cup Predict — Predictions Page
"""

import streamlit as st
from streamlit_autorefresh import st_autorefresh
import plotly.graph_objects as go
import plotly.express as px
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import APP_NAME, REFRESH_INTERVALS, COLORS
from utils.styles import MAIN_CSS
from utils.components import (
    render_prediction_card,
    section_header,
    no_data_card,
    get_flag_url,
)
from utils.api_client import get_matches, get_standings
from utils.predictor import predict_all_upcoming

# ─── PAGE CONFIG ───────────────────────────────────────────────────────────────
st.set_page_config(page_title=f"Predictions — {APP_NAME}", page_icon="🎯", layout="wide")
st.markdown(MAIN_CSS, unsafe_allow_html=True)
st_autorefresh(interval=REFRESH_INTERVALS["slow"] * 1000, key="pred_refresh")

with st.sidebar:
    st.markdown("""
    <div style="text-align:center;padding:1rem 0 0.5rem;">
      <div style="font-size:2rem;">⚽</div>
      <div style="font-weight:900;font-size:1.1rem;color:#00AEEF;letter-spacing:2px;">WORLD CUP PREDICT</div>
    </div>
    <hr style="border-color:rgba(0,174,239,0.2);margin:0.5rem 0;">
    """, unsafe_allow_html=True)

st.markdown("""
<div style="margin-bottom:1.5rem;">
  <h1 style="font-size:2rem;font-weight:900;color:#C9A227;letter-spacing:3px;margin:0;">🎯 PREDICTIONS</h1>
  <p style="color:rgba(255,255,255,0.5);font-size:0.85rem;margin-top:0.25rem;letter-spacing:1px;">AI-Powered Match Predictions</p>
</div>
""", unsafe_allow_html=True)

# ─── LOAD DATA ────────────────────────────────────────────────────────────────
with st.spinner("Running prediction engine..."):
    all_matches = get_matches()
    standings = get_standings()

if not standings:
    no_data_card(
        "Standings data is not available yet. Predictions require match data to compute.",
        "⏳"
    )
    st.info("The prediction engine uses standings and results from the tournament. Check back once matches begin.")
    st.stop()

predictions = predict_all_upcoming(all_matches, standings, all_matches)

# ─── SUMMARY STATS ────────────────────────────────────────────────────────────
if predictions:
    col1, col2, col3, col4 = st.columns(4)
    avg_conf = sum(p["confidence"] for p in predictions) / len(predictions)
    high_conf = [p for p in predictions if p["confidence"] >= 70]
    most_fav = max(predictions, key=lambda p: p["favorite_prob"]) if predictions else None

    with col1:
        st.metric("Predictions", len(predictions))
    with col2:
        st.metric("Avg Confidence", f"{avg_conf:.1f}%")
    with col3:
        st.metric("High Confidence", len(high_conf))
    with col4:
        fav_name = most_fav["favorite"] if most_fav else "—"
        st.metric("Strongest Favorite", fav_name[:16] if fav_name else "—")

# ─── FILTER & SORT ────────────────────────────────────────────────────────────
section_header("Match Predictions", "🎯")
col_f, col_s = st.columns([2, 1])
with col_f:
    conf_filter = st.selectbox(
        "Filter by confidence",
        ["All", "High (≥70%)", "Medium (45-69%)", "Low (<45%)"],
        key="pred_filter",
    )
with col_s:
    sort_pred = st.selectbox(
        "Sort by",
        ["Date", "Confidence ↓", "Home Win %", "Away Win %"],
        key="pred_sort",
    )

filtered_preds = predictions[:]
if conf_filter == "High (≥70%)":
    filtered_preds = [p for p in filtered_preds if p["confidence"] >= 70]
elif conf_filter == "Medium (45-69%)":
    filtered_preds = [p for p in filtered_preds if 45 <= p["confidence"] < 70]
elif conf_filter == "Low (<45%)":
    filtered_preds = [p for p in filtered_preds if p["confidence"] < 45]

if sort_pred == "Confidence ↓":
    filtered_preds.sort(key=lambda p: p["confidence"], reverse=True)
elif sort_pred == "Home Win %":
    filtered_preds.sort(key=lambda p: p["home_win_prob"], reverse=True)
elif sort_pred == "Away Win %":
    filtered_preds.sort(key=lambda p: p["away_win_prob"], reverse=True)

st.markdown(f"""
<div style="font-size:0.82rem;color:rgba(255,255,255,0.45);margin-bottom:0.75rem;">
  Showing <b style="color:#C9A227;">{len(filtered_preds)}</b> predictions
</div>
""", unsafe_allow_html=True)

# ─── PREDICTIONS LIST ─────────────────────────────────────────────────────────
if filtered_preds:
    for pred in filtered_preds:
        render_prediction_card(pred)
else:
    no_data_card("No predictions match your filter.", "🔍")

# ─── PROBABILITY OVERVIEW CHART ───────────────────────────────────────────────
if predictions:
    section_header("Prediction Overview Chart", "📊")

    tab1, tab2 = st.tabs(["📊 Win Probabilities", "🎯 Confidence Distribution"])

    with tab1:
        labels = [f"{p['home_team'][:10]} vs {p['away_team'][:10]}" for p in predictions[:12]]
        home_probs = [p["home_win_prob"] for p in predictions[:12]]
        draw_probs = [p["draw_prob"] for p in predictions[:12]]
        away_probs = [p["away_win_prob"] for p in predictions[:12]]

        fig = go.Figure()
        fig.add_bar(name="Home Win", x=labels, y=home_probs, marker_color=COLORS["light_blue"])
        fig.add_bar(name="Draw", x=labels, y=draw_probs, marker_color="#666")
        fig.add_bar(name="Away Win", x=labels, y=away_probs, marker_color=COLORS["gold"])
        fig.update_layout(
            barmode="stack",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="white"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02),
            xaxis=dict(tickangle=-35, gridcolor="rgba(255,255,255,0.05)"),
            yaxis=dict(title="Probability (%)", gridcolor="rgba(255,255,255,0.05)"),
            height=380,
            margin=dict(l=40, r=20, t=40, b=80),
        )
        st.plotly_chart(fig, use_container_width=True)

    with tab2:
        conf_values = [p["confidence"] for p in predictions]
        fig2 = go.Figure()
        fig2.add_trace(go.Histogram(
            x=conf_values,
            nbinsx=10,
            marker_color=COLORS["gold"],
            opacity=0.85,
        ))
        fig2.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="white"),
            xaxis=dict(title="Confidence Score (%)", gridcolor="rgba(255,255,255,0.05)"),
            yaxis=dict(title="Number of Matches", gridcolor="rgba(255,255,255,0.05)"),
            height=320,
            margin=dict(l=40, r=20, t=20, b=60),
        )
        st.plotly_chart(fig2, use_container_width=True)

# ─── METHODOLOGY ──────────────────────────────────────────────────────────────
with st.expander("📖 How does the prediction engine work?"):
    st.markdown("""
    <div style="color:rgba(255,255,255,0.75);font-size:0.88rem;line-height:1.7;">
    <b style="color:#00AEEF;">The prediction model uses a multi-factor statistical approach:</b><br><br>
    <b>1. Poisson Goal Model</b> — Expected goals are calculated from each team's attack and defense rates relative to the tournament average. Goals per game are modeled using independent Poisson distributions.<br><br>
    <b>2. Form Analysis</b> — The last 5 match results are converted into a weighted form score, with more recent results carrying greater importance.<br><br>
    <b>3. Goal Difference Factor</b> — Teams with a positive goal difference receive a multiplicative boost to their expected goals, reflecting overall dominance.<br><br>
    <b>4. Ensemble Blending</b> — The Poisson model (65%) and form-based model (35%) are blended to produce final probabilities.<br><br>
    <b>5. Confidence Score</b> — Based on how much data is available (matches played, results history) and how consistent the form signal is.<br><br>
    <i>No random numbers are used. All predictions are deterministic and data-driven.</i>
    </div>
    """, unsafe_allow_html=True)