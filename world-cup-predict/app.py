"""
World Cup Predict — Main Entry Point / Home Page
"""

import streamlit as st
from streamlit_autorefresh import st_autorefresh
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import APP_NAME, APP_SUBTITLE, REFRESH_INTERVALS
from utils.styles import MAIN_CSS
from utils.components import (
    render_hero,
    section_header,
    stat_card,
    no_data_card,
    render_match_card,
    get_flag_url,
    flag_img,
    is_live,
    format_date,
)
from utils.api_client import (
    get_matches,
    get_standings,
    get_teams,
    get_live_matches,
    get_competition_info,
    get_api_metrics,
)

# ─── PAGE CONFIG ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title=APP_NAME,
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(MAIN_CSS, unsafe_allow_html=True)

# ─── AUTO REFRESH ──────────────────────────────────────────────────────────────
st_autorefresh(interval=REFRESH_INTERVALS["normal"] * 1000, key="home_refresh")

# ─── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center;padding:1rem 0 0.5rem;">
      <div style="font-size:2rem;">⚽</div>
      <div style="font-weight:900;font-size:1.1rem;color:#00AEEF;letter-spacing:2px;">WORLD CUP PREDICT</div>
      <div style="font-size:0.72rem;color:rgba(255,255,255,0.4);margin-top:0.25rem;">AI-Powered Predictions</div>
    </div>
    <hr style="border-color:rgba(0,174,239,0.2);margin:0.5rem 0;">
    """, unsafe_allow_html=True)

    st.markdown("### ⚙️ Settings")
    refresh_opt = st.selectbox(
        "Auto-refresh interval",
        options=["60s", "120s", "300s"],
        index=1,
        key="refresh_select",
    )

    st.markdown("---")
    st.markdown("""
    <div style="font-size:0.75rem;color:rgba(255,255,255,0.35);text-align:center;">
      Powered by football-data.org<br/>
      Version 1.0.0
    </div>
    """, unsafe_allow_html=True)

# ─── HERO ─────────────────────────────────────────────────────────────────────
render_hero()

# ─── LOAD DATA ────────────────────────────────────────────────────────────────
with st.spinner("Loading tournament data..."):
    all_matches = get_matches()
    standings = get_standings()
    teams = get_teams()
    live_matches = get_live_matches()
    comp_info = get_competition_info()
    metrics = get_api_metrics()

# ─── TOP STATS ────────────────────────────────────────────────────────────────
section_header("Tournament Overview", "🏆")

finished = [m for m in all_matches if m.get("status") == "FINISHED"]
upcoming = [m for m in all_matches if m.get("status") in ("SCHEDULED", "TIMED")]
groups_set = set()
for grp in standings:
    g = grp.get("group", "")
    if g:
        groups_set.add(g)

cols = st.columns(5)
with cols[0]:
    stat_card(len(all_matches), "Total Matches", "⚽")
with cols[1]:
    stat_card(len(teams), "Total Teams", "👥")
with cols[2]:
    stat_card(len(groups_set) or "—", "Groups", "🔢")
with cols[3]:
    live_count = len(live_matches)
    live_val = f"🔴 {live_count}" if live_count > 0 else live_count
    stat_card(live_val, "Live Now", "🔴")
with cols[4]:
    stat_card(len(upcoming), "Upcoming", "📅")

# ─── COMPETITION INFO ─────────────────────────────────────────────────────────
if comp_info:
    section_header("Competition Info", "📋")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Tournament", comp_info.get("name", "—"))
    with c2:
        st.metric("Area", comp_info.get("area", {}).get("name", "—"))
    with c3:
        st.metric("Season", comp_info.get("currentSeason", {}).get("startDate", "—")[:4] if comp_info.get("currentSeason") else "—")
    with c4:
        st.metric("Status", metrics.get("api_status", "—").upper())

# ─── LIVE MATCHES ─────────────────────────────────────────────────────────────
if live_matches:
    section_header("Live Matches", "🔴")
    for match in live_matches:
        render_match_card(match, show_score=True)

# ─── RECENT RESULTS ───────────────────────────────────────────────────────────
section_header("Recent Results", "📊")
recent = sorted(
    [m for m in all_matches if m.get("status") == "FINISHED"],
    key=lambda m: m.get("utcDate", ""),
    reverse=True,
)[:6]

if recent:
    cols = st.columns(2)
    for i, match in enumerate(recent):
        with cols[i % 2]:
            render_match_card(match, show_score=True)
else:
    no_data_card("No finished matches yet.", "📋")

# ─── UPCOMING MATCHES ─────────────────────────────────────────────────────────
section_header("Next Matches", "📅")
next_up = sorted(upcoming, key=lambda m: m.get("utcDate", ""))[:6]

if next_up:
    cols = st.columns(2)
    for i, match in enumerate(next_up):
        with cols[i % 2]:
            render_match_card(match, show_score=False)
else:
    no_data_card("No upcoming matches found.", "📭")

# ─── TEAM QUICK GRID ──────────────────────────────────────────────────────────
if teams:
    section_header("Participating Teams", "👥")
    n_cols = 5
    cols = st.columns(n_cols)
    for i, team in enumerate(teams[:20]):
        name = team.get("name", "")
        flag_url = get_flag_url(name, team.get("crest", ""))
        with cols[i % n_cols]:
            st.markdown(f"""
            <div style="text-align:center;padding:0.5rem;margin-bottom:0.4rem;">
              {flag_img(flag_url, 48)}
              <div style="font-size:0.72rem;color:rgba(255,255,255,0.7);margin-top:4px;font-weight:600;">{name}</div>
            </div>
            """, unsafe_allow_html=True)