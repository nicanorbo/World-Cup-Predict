"""
World Cup Predict — Teams Page
"""

import streamlit as st
from streamlit_autorefresh import st_autorefresh
import plotly.graph_objects as go
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import APP_NAME, REFRESH_INTERVALS, COLORS
from utils.styles import MAIN_CSS
from utils.components import (
    render_team_card,
    section_header,
    no_data_card,
    get_flag_url,
    flag_img,
    form_badges_html,
)
from utils.api_client import get_teams, get_standings, get_matches, get_team_matches
from utils.predictor import compute_team_strengths
from utils.calculations import form_score

# ─── PAGE CONFIG ───────────────────────────────────────────────────────────────
st.set_page_config(page_title=f"Teams — {APP_NAME}", page_icon="👥", layout="wide")
st.markdown(MAIN_CSS, unsafe_allow_html=True)
st_autorefresh(interval=REFRESH_INTERVALS["slow"] * 1000, key="teams_refresh")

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
  <h1 style="font-size:2rem;font-weight:900;color:#00AEEF;letter-spacing:3px;margin:0;">👥 TEAMS</h1>
  <p style="color:rgba(255,255,255,0.5);font-size:0.85rem;margin-top:0.25rem;letter-spacing:1px;">All Competing Nations</p>
</div>
""", unsafe_allow_html=True)

# ─── LOAD DATA ────────────────────────────────────────────────────────────────
with st.spinner("Loading teams and standings..."):
    teams = get_teams()
    standings = get_standings()
    all_matches = get_matches()

# ─── COMPUTE TEAM STRENGTHS ───────────────────────────────────────────────────
team_strength_data = []
if standings:
    team_strength_data = compute_team_strengths(standings)

# Build ID → strength lookup
strength_lookup: dict[int, dict] = {}
for ts in team_strength_data:
    strength_lookup[ts.get("team_id", 0)] = ts

# ─── FILTER CONTROLS ──────────────────────────────────────────────────────────
col_f, col_s = st.columns([2, 1])
with col_f:
    search_team = st.text_input("🔍 Search team...", key="team_search", placeholder="e.g. Argentina, Spain...")
with col_s:
    sort_by = st.selectbox(
        "Sort by",
        ["Strength", "Group", "Points", "Goals Scored", "Name"],
        key="team_sort",
    )

# ─── SELECT TEAM FOR PROFILE ───────────────────────────────────────────────────
all_team_names = sorted([t.get("name", "") for t in teams]) if teams else []
selected_team_name = st.selectbox(
    "🔎 View Team Profile",
    ["— Select a team —"] + all_team_names,
    key="team_profile_select",
)

# ─── TEAM PROFILE VIEW ────────────────────────────────────────────────────────
if selected_team_name and selected_team_name != "— Select a team —":
    st.markdown("<hr style='border-color:rgba(0,174,239,0.15);'>", unsafe_allow_html=True)
    team_obj = next((t for t in teams if t.get("name") == selected_team_name), None)

    if team_obj:
        team_id = team_obj.get("id")
        flag_url = get_flag_url(selected_team_name, team_obj.get("crest", ""))
        ts_data = strength_lookup.get(team_id, {})

        c1, c2 = st.columns([1, 3])
        with c1:
            st.markdown(f"""
            <div style="text-align:center;padding:1.5rem 0;">
              {flag_img(flag_url, 120)}
              <div style="font-size:1.2rem;font-weight:900;color:#fff;margin-top:0.75rem;">{selected_team_name}</div>
              <div style="margin-top:0.5rem;"><span class="badge badge-group">{ts_data.get('group','—')}</span></div>
            </div>
            """, unsafe_allow_html=True)
        with c2:
            if ts_data:
                m1, m2, m3, m4, m5, m6 = st.columns(6)
                m1.metric("Played", ts_data.get("played", 0))
                m2.metric("Won", ts_data.get("won", 0))
                m3.metric("Drawn", ts_data.get("drawn", 0))
                m4.metric("Lost", ts_data.get("lost", 0))
                m5.metric("GF", ts_data.get("goals_for", 0))
                m6.metric("GA", ts_data.get("goals_against", 0))

                st.markdown("<br>", unsafe_allow_html=True)
                p1, p2, p3, p4 = st.columns(4)
                p1.metric("Points", ts_data.get("points", 0))
                p2.metric("Strength Index", f"{ts_data.get('strength', 0):.0f}/100")
                p3.metric("Advance Prob", f"{ts_data.get('advancement_prob', 0):.1f}%")
                p4.metric("Win Tournament", f"{ts_data.get('win_tournament_prob', 0):.2f}%")

        # Recent form from all_matches
        def get_form(tid, matches, n=5):
            results = []
            finished = [
                m for m in matches
                if m.get("status") == "FINISHED"
                and (m.get("homeTeam", {}).get("id") == tid or m.get("awayTeam", {}).get("id") == tid)
            ]
            finished_sorted = sorted(finished, key=lambda m: m.get("utcDate", ""), reverse=True)[:n]
            for m in finished_sorted:
                home_id = m.get("homeTeam", {}).get("id")
                score = m.get("score", {}).get("fullTime", {})
                h_goals = score.get("home") or 0
                a_goals = score.get("away") or 0
                if tid == home_id:
                    results.append("W" if h_goals > a_goals else ("D" if h_goals == a_goals else "L"))
                else:
                    results.append("W" if a_goals > h_goals else ("D" if a_goals == h_goals else "L"))
            return results

        form = get_form(team_id, all_matches)
        if form:
            section_header("Recent Form", "📈")
            st.markdown(f"""
            <div style="display:flex;align-items:center;gap:0.5rem;margin-bottom:1rem;">
              {form_badges_html(form)}
              <span style="color:rgba(255,255,255,0.4);font-size:0.8rem;margin-left:0.5rem;">
                Form score: {form_score(form)*100:.0f}%
              </span>
            </div>
            """, unsafe_allow_html=True)

        # Qualification probabilities chart
        if ts_data:
            section_header("Tournament Probabilities", "🏆")
            stages = ["Qualify (Group)", "Quarter-finals", "Semi-finals", "Final", "Win Tournament"]
            adv = ts_data.get("advancement_prob", 0)
            win = ts_data.get("win_tournament_prob", 0)
            fin = min(ts_data.get("reach_final_prob", 0), 100)
            semi = min(ts_data.get("reach_semi_prob", 0), 100)
            qtr = min(semi * 1.8, 100)
            probs = [adv, qtr, semi, fin, win]

            fig = go.Figure(go.Bar(
                x=probs,
                y=stages,
                orientation="h",
                marker=dict(
                    color=[COLORS["light_blue"], COLORS["light_blue"], COLORS["gold"], COLORS["gold"], "#C9A227"],
                    opacity=0.85,
                ),
                text=[f"{v:.1f}%" for v in probs],
                textposition="inside",
                textfont=dict(color="white", size=12),
            ))
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="white"),
                xaxis=dict(range=[0, 100], title="Probability (%)", gridcolor="rgba(255,255,255,0.07)"),
                yaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
                height=280,
                margin=dict(l=140, r=20, t=20, b=40),
            )
            st.plotly_chart(fig, use_container_width=True)

        # Team's matches
        section_header("Matches", "📅")
        team_matches = [
            m for m in all_matches
            if m.get("homeTeam", {}).get("id") == team_id
            or m.get("awayTeam", {}).get("id") == team_id
        ]
        if team_matches:
            from utils.components import render_match_card
            for match in sorted(team_matches, key=lambda m: m.get("utcDate", ""))[:8]:
                render_match_card(match, show_score=True)
        else:
            no_data_card("No matches found for this team.", "📭")

    st.markdown("<hr style='border-color:rgba(0,174,239,0.15);'>", unsafe_allow_html=True)

# ─── TEAMS GRID ───────────────────────────────────────────────────────────────
section_header("All Teams", "👥")

if team_strength_data:
    display_data = team_strength_data[:]

    if search_team:
        sl = search_team.lower()
        display_data = [t for t in display_data if sl in t["team_name"].lower()]

    if sort_by == "Group":
        display_data.sort(key=lambda t: (t.get("group", ""), -t.get("strength", 0)))
    elif sort_by == "Points":
        display_data.sort(key=lambda t: t.get("points", 0), reverse=True)
    elif sort_by == "Goals Scored":
        display_data.sort(key=lambda t: t.get("goals_for", 0), reverse=True)
    elif sort_by == "Name":
        display_data.sort(key=lambda t: t.get("team_name", ""))
    # Strength is default (already sorted)

    st.markdown(f"""
    <div style="font-size:0.82rem;color:rgba(255,255,255,0.45);margin-bottom:0.75rem;">
      Showing <b style="color:#00AEEF;">{len(display_data)}</b> teams
    </div>
    """, unsafe_allow_html=True)

    n_cols = 4
    for row_start in range(0, len(display_data), n_cols):
        row = display_data[row_start:row_start + n_cols]
        cols = st.columns(n_cols)
        for j, team_data in enumerate(row):
            with cols[j]:
                render_team_card(team_data)
elif teams:
    # Fall back to basic team grid if no standings
    n_cols = 4
    for i in range(0, len(teams), n_cols):
        row = teams[i:i + n_cols]
        cols = st.columns(n_cols)
        for j, team in enumerate(row):
            name = team.get("name", "")
            flag_url = get_flag_url(name, team.get("crest", ""))
            with cols[j]:
                st.markdown(f"""
                <div class="team-card">
                  {flag_img(flag_url, 72)}
                  <div style="font-weight:800;font-size:0.95rem;margin:0.5rem 0;">{name}</div>
                </div>
                """, unsafe_allow_html=True)
else:
    no_data_card("No team data available.", "👥")