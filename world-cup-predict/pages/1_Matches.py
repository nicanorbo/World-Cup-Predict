"""
World Cup Predict — Matches Page
"""

import streamlit as st
from streamlit_autorefresh import st_autorefresh
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import APP_NAME, REFRESH_INTERVALS
from utils.styles import MAIN_CSS
from utils.components import (
    render_match_card,
    section_header,
    no_data_card,
    is_live,
    format_date,
)
from utils.api_client import get_matches, get_live_matches

# ─── PAGE CONFIG ───────────────────────────────────────────────────────────────
st.set_page_config(page_title=f"Matches — {APP_NAME}", page_icon="⚽", layout="wide")
st.markdown(MAIN_CSS, unsafe_allow_html=True)

# ─── AUTO REFRESH ──────────────────────────────────────────────────────────────
st_autorefresh(interval=REFRESH_INTERVALS["fast"] * 1000, key="matches_refresh")

# ─── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center;padding:1rem 0 0.5rem;">
      <div style="font-size:2rem;">⚽</div>
      <div style="font-weight:900;font-size:1.1rem;color:#00AEEF;letter-spacing:2px;">WORLD CUP PREDICT</div>
    </div>
    <hr style="border-color:rgba(0,174,239,0.2);margin:0.5rem 0;">
    """, unsafe_allow_html=True)

# ─── HEADER ───────────────────────────────────────────────────────────────────
st.markdown("""
<div style="margin-bottom:1.5rem;">
  <h1 style="font-size:2rem;font-weight:900;color:#00AEEF;letter-spacing:3px;margin:0;">⚽ MATCHES</h1>
  <p style="color:rgba(255,255,255,0.5);font-size:0.85rem;margin-top:0.25rem;letter-spacing:1px;">All FIFA World Cup Fixtures</p>
</div>
""", unsafe_allow_html=True)

# ─── LOAD DATA ────────────────────────────────────────────────────────────────
with st.spinner("Loading matches..."):
    all_matches = get_matches()
    live_matches = get_live_matches()

# ─── FILTERS ──────────────────────────────────────────────────────────────────
col_filter, col_search, col_sort = st.columns([2, 2, 1])

with col_filter:
    filter_opt = st.selectbox(
        "Filter by status",
        ["All", "Live", "Today", "Upcoming", "Finished"],
        key="match_filter",
    )

with col_search:
    search_term = st.text_input("🔍 Search team...", key="match_search", placeholder="e.g. Brazil, France...")

with col_sort:
    sort_order = st.selectbox("Sort", ["Newest first", "Oldest first"], key="match_sort")

# ─── FILTER LOGIC ─────────────────────────────────────────────────────────────
from datetime import datetime, timezone, date as date_type

filtered = all_matches[:]

if filter_opt == "Live":
    filtered = [m for m in filtered if is_live(m.get("status", ""))]
elif filter_opt == "Today":
    today = datetime.now(timezone.utc).date()
    def is_today(m):
        try:
            dt = datetime.fromisoformat(m.get("utcDate", "").replace("Z", "+00:00"))
            return dt.date() == today
        except Exception:
            return False
    filtered = [m for m in filtered if is_today(m)]
elif filter_opt == "Upcoming":
    filtered = [m for m in filtered if m.get("status") in ("SCHEDULED", "TIMED")]
elif filter_opt == "Finished":
    filtered = [m for m in filtered if m.get("status") == "FINISHED"]

if search_term:
    search_lower = search_term.lower()
    filtered = [
        m for m in filtered
        if search_lower in m.get("homeTeam", {}).get("name", "").lower()
        or search_lower in m.get("awayTeam", {}).get("name", "").lower()
    ]

filtered = sorted(
    filtered,
    key=lambda m: m.get("utcDate", ""),
    reverse=(sort_order == "Newest first"),
)

# ─── RESULT COUNT ─────────────────────────────────────────────────────────────
st.markdown(f"""
<div style="margin:0.75rem 0;font-size:0.82rem;color:rgba(255,255,255,0.45);">
  Showing <b style="color:#00AEEF;">{len(filtered)}</b> of <b>{len(all_matches)}</b> matches
</div>
""", unsafe_allow_html=True)

# ─── LIVE MATCHES SECTION ─────────────────────────────────────────────────────
if live_matches and filter_opt in ("All", "Live"):
    section_header("🔴 Live Right Now", "")
    for match in live_matches:
        render_match_card(match, show_score=True)
    st.markdown("<hr style='border-color:rgba(255,255,255,0.08);'>", unsafe_allow_html=True)

# ─── GROUP BY DATE ────────────────────────────────────────────────────────────
if filtered:
    from collections import defaultdict
    by_date: dict[str, list] = defaultdict(list)
    for m in filtered:
        try:
            dt = datetime.fromisoformat(m.get("utcDate", "").replace("Z", "+00:00"))
            dk = dt.strftime("%A, %d %B %Y")
        except Exception:
            dk = "Unknown Date"
        by_date[dk].append(m)

    dates_sorted = sorted(by_date.keys(), reverse=(sort_order == "Newest first"))

    for date_key in dates_sorted:
        matches_on_day = by_date[date_key]
        section_header(date_key, "📅")
        cols = st.columns(2)
        for i, match in enumerate(matches_on_day):
            with cols[i % 2]:
                render_match_card(match, show_score=True)
else:
    no_data_card(f"No matches found for filter: {filter_opt}", "📭")