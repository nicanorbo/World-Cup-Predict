"""
World Cup Predict - Reusable UI Components
"""

from __future__ import annotations
import streamlit as st
from datetime import datetime, timezone
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import COUNTRY_CODES, FLAG_CDN, COLORS


# ─────────────────────────────────────────────
# FLAG & COUNTRY HELPERS
# ─────────────────────────────────────────────

def get_flag_url(team_name: str, crest_url: str = None) -> str:
    """Return flag image URL for a team. Falls back to FlagCDN."""
    code = COUNTRY_CODES.get(team_name, "")
    if code:
        return f"{FLAG_CDN}/{code}.png"
    if crest_url:
        return crest_url
    return f"{FLAG_CDN}/xx.png"


def flag_img(url: str, width: int = 60) -> str:
    return f'<img src="{url}" width="{width}" style="border-radius:4px; object-fit:cover;" />'


# ─────────────────────────────────────────────
# MATCH STATUS HELPERS
# ─────────────────────────────────────────────

STATUS_LABELS = {
    "SCHEDULED": "Scheduled",
    "TIMED": "Upcoming",
    "IN_PLAY": "🔴 LIVE",
    "PAUSED": "🔴 PAUSED",
    "HALFTIME": "🔴 HALF-TIME",
    "FINISHED": "Finished",
    "SUSPENDED": "Suspended",
    "POSTPONED": "Postponed",
    "CANCELLED": "Cancelled",
    "AWARDED": "Awarded",
}

STATUS_BADGE_CLASS = {
    "IN_PLAY": "badge-live",
    "PAUSED": "badge-live",
    "HALFTIME": "badge-live",
    "FINISHED": "badge-finished",
    "SCHEDULED": "badge-scheduled",
    "TIMED": "badge-upcoming",
}

LIVE_STATUSES = {"IN_PLAY", "PAUSED", "HALFTIME"}


def is_live(status: str) -> bool:
    return status in LIVE_STATUSES


def format_date(utc_str: str) -> tuple[str, str]:
    """Returns (date_str, time_str) formatted for display."""
    try:
        dt = datetime.fromisoformat(utc_str.replace("Z", "+00:00"))
        return dt.strftime("%d %b %Y"), dt.strftime("%H:%M UTC")
    except Exception:
        return utc_str, ""


def status_badge_html(status: str) -> str:
    label = STATUS_LABELS.get(status, status)
    cls = STATUS_BADGE_CLASS.get(status, "badge-scheduled")
    return f'<span class="badge {cls}">{label}</span>'


# ─────────────────────────────────────────────
# MATCH CARD
# ─────────────────────────────────────────────

def render_match_card(match: dict, show_score: bool = True):
    home = match.get("homeTeam", {})
    away = match.get("awayTeam", {})
    status = match.get("status", "")
    score = match.get("score", {})
    full = score.get("fullTime", {})
    h_goals = full.get("home")
    a_goals = full.get("away")
    minute = match.get("minute")
    date_str, time_str = format_date(match.get("utcDate", ""))
    group = match.get("group", "")
    stage = match.get("stage", "").replace("_", " ").title()

    home_flag = get_flag_url(home.get("name", ""), home.get("crest", ""))
    away_flag = get_flag_url(away.get("name", ""), away.get("crest", ""))

    live = is_live(status)

    # Score display
    if show_score and h_goals is not None and a_goals is not None:
        score_html = f'<div class="score-text">{h_goals} – {a_goals}</div>'
    elif live:
        score_html = '<div class="vs-text">LIVE</div>'
    else:
        score_html = '<div class="vs-text">VS</div>'

    minute_html = f'<div style="font-size:0.78rem;color:#ff6666;font-weight:700;">{minute}\'' if live and minute else ""

    group_badge = f'<span class="badge badge-group">{group}</span>' if group else f'<span class="badge badge-group">{stage}</span>'

    st.markdown(f"""
    <div class="match-card">
      <div class="match-teams">
        <div class="team-block">
          {flag_img(home_flag, 56)}
          <div class="team-name-card">{home.get('name','TBD')}</div>
        </div>
        <div class="vs-block">
          {score_html}
          {minute_html}
        </div>
        <div class="team-block">
          {flag_img(away_flag, 56)}
          <div class="team-name-card">{away.get('name','TBD')}</div>
        </div>
      </div>
      <div class="match-meta">
        {status_badge_html(status)}
        {group_badge}
        <span>📅 {date_str}</span>
        <span>🕐 {time_str}</span>
      </div>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# PREDICTION CARD
# ─────────────────────────────────────────────

def render_prediction_card(pred: dict):
    conf = pred.get("confidence", 50)
    if conf >= 70:
        conf_cls = "confidence-high"
        conf_label = "High"
    elif conf >= 45:
        conf_cls = "confidence-medium"
        conf_label = "Medium"
    else:
        conf_cls = "confidence-low"
        conf_label = "Low"

    home = pred.get("home_team", "Home")
    away = pred.get("away_team", "Away")
    home_win = pred.get("home_win_prob", 33)
    draw = pred.get("draw_prob", 34)
    away_win = pred.get("away_win_prob", 33)
    score = pred.get("predicted_score", "? - ?")
    fav = pred.get("favorite", "")
    fav_prob = pred.get("favorite_prob", 0)
    date_str, time_str = format_date(pred.get("date", ""))
    group = pred.get("group", pred.get("stage", ""))

    home_flag = get_flag_url(home)
    away_flag = get_flag_url(away)

    home_form = pred.get("home_form", [])
    away_form = pred.get("away_form", [])

    def form_badges(form_list):
        if not form_list:
            return "<span style='color:rgba(255,255,255,0.3);font-size:0.75rem;'>No data</span>"
        return "".join(
            f'<span class="form-badge form-{r.lower()}">{r}</span>'
            for r in form_list
        )

    st.markdown(f"""
    <div class="prediction-card">
      <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:1rem;flex-wrap:wrap;gap:0.5rem;">
        <div style="display:flex;align-items:center;gap:0.5rem;">
          {flag_img(home_flag, 40)}
          <span style="font-weight:800;font-size:1rem;">{home}</span>
        </div>
        <div style="text-align:center;">
          <div class="predicted-score">{score}</div>
          <div style="font-size:0.75rem;color:rgba(255,255,255,0.5);">Predicted Score</div>
        </div>
        <div style="display:flex;align-items:center;gap:0.5rem;">
          <span style="font-weight:800;font-size:1rem;">{away}</span>
          {flag_img(away_flag, 40)}
        </div>
      </div>

      <div style="margin:0.75rem 0;">
        <div class="prob-bar-container">
          <div class="prob-label"><span>🏠 {home} Win</span><span>{home_win}%</span></div>
          <div class="prob-bar-track"><div class="prob-bar-fill-blue" style="width:{home_win}%"></div></div>
        </div>
        <div class="prob-bar-container">
          <div class="prob-label"><span>🤝 Draw</span><span>{draw}%</span></div>
          <div class="prob-bar-track"><div class="prob-bar-fill-gray" style="width:{draw}%"></div></div>
        </div>
        <div class="prob-bar-container">
          <div class="prob-label"><span>✈️ {away} Win</span><span>{away_win}%</span></div>
          <div class="prob-bar-track"><div class="prob-bar-fill-gold" style="width:{away_win}%"></div></div>
        </div>
      </div>

      <div style="display:flex;justify-content:space-between;align-items:center;margin-top:1rem;flex-wrap:wrap;gap:0.5rem;">
        <div>
          <div style="font-size:0.75rem;color:rgba(255,255,255,0.5);">Favorite</div>
          <div style="font-weight:800;color:#C9A227;">⭐ {fav} ({fav_prob}%)</div>
        </div>
        <div>
          <span class="confidence-badge {conf_cls}">🎯 {conf_label} Confidence ({conf}%)</span>
        </div>
        <div style="text-align:right;">
          <div style="font-size:0.75rem;color:rgba(255,255,255,0.5);">{date_str}</div>
          <div style="font-size:0.78rem;color:{COLORS['light_blue']};">{group}</div>
        </div>
      </div>

      <div style="display:flex;justify-content:space-between;margin-top:0.75rem;flex-wrap:wrap;gap:0.5rem;">
        <div>
          <div style="font-size:0.7rem;color:rgba(255,255,255,0.4);margin-bottom:4px;">Form — {home}</div>
          {form_badges(home_form)}
        </div>
        <div style="text-align:right;">
          <div style="font-size:0.7rem;color:rgba(255,255,255,0.4);margin-bottom:4px;">Form — {away}</div>
          {form_badges(away_form)}
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# HERO BANNER
# ─────────────────────────────────────────────

def render_hero(title: str = "WORLD CUP PREDICT", subtitle: str = "AI-Powered FIFA World Cup Predictions"):
    st.markdown(f"""
    <div class="hero-banner">
      <div style="font-size:3rem;margin-bottom:0.2rem;">⚽</div>
      <div class="hero-title">{title}</div>
      <div class="hero-subtitle">{subtitle}</div>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# SECTION HEADER
# ─────────────────────────────────────────────

def section_header(title: str, icon: str = ""):
    st.markdown(f"""
    <div class="section-header">
      <div class="section-title">{icon} {title}</div>
      <div class="section-header-line"></div>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# STAT CARD
# ─────────────────────────────────────────────

def stat_card(value, label: str, icon: str = ""):
    st.markdown(f"""
    <div class="stat-card">
      <div style="font-size:1.6rem;">{icon}</div>
      <div class="stat-value">{value}</div>
      <div class="stat-label">{label}</div>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# TEAM CARD
# ─────────────────────────────────────────────

def render_team_card(team_data: dict):
    name = team_data.get("team_name", "")
    group = team_data.get("group", "")
    played = team_data.get("played", 0)
    won = team_data.get("won", 0)
    drawn = team_data.get("drawn", 0)
    lost = team_data.get("lost", 0)
    gf = team_data.get("goals_for", 0)
    ga = team_data.get("goals_against", 0)
    pts = team_data.get("points", 0)
    strength = team_data.get("strength", 50)
    flag_url = get_flag_url(name, team_data.get("team_crest", ""))

    st.markdown(f"""
    <div class="team-card">
      {flag_img(flag_url, 72)}
      <div style="font-weight:800;font-size:1rem;margin:0.5rem 0 0.25rem;">{name}</div>
      <div style="margin-bottom:0.6rem;">
        <span class="badge badge-group">{group}</span>
      </div>
      <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:0.3rem;font-size:0.78rem;color:rgba(255,255,255,0.6);">
        <div><b style="color:#C9A227;">{won}</b><br/>Wins</div>
        <div><b style="color:#888;">{drawn}</b><br/>Draws</div>
        <div><b style="color:#FF6D6D;">{lost}</b><br/>Losses</div>
      </div>
      <div style="margin-top:0.5rem;font-size:0.78rem;color:rgba(255,255,255,0.5);">
        ⚽ {gf} GF · {ga} GA · 🏆 {pts} pts
      </div>
      <div style="margin-top:0.5rem;">
        <div style="font-size:0.7rem;color:rgba(255,255,255,0.4);margin-bottom:2px;">Strength</div>
        <div class="prob-bar-track">
          <div class="prob-bar-fill-blue" style="width:{min(strength,100)}%"></div>
        </div>
        <div style="font-size:0.75rem;color:#00AEEF;font-weight:700;">{strength:.0f}/100</div>
      </div>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# API STATUS CARD
# ─────────────────────────────────────────────

def render_api_status(metrics: dict):
    status = metrics.get("api_status", "unknown")
    dot_cls = (
        "status-online" if status == "online"
        else "status-warning" if status in ("rate_limited", "timeout")
        else "status-offline"
    )
    label = status.replace("_", " ").upper()
    st.markdown(f"""
    <div class="data-card">
      <div style="display:flex;align-items:center;gap:0.5rem;margin-bottom:0.75rem;">
        <span class="status-dot {dot_cls}"></span>
        <span style="font-weight:800;font-size:0.95rem;">API Status: {label}</span>
      </div>
      <div class="data-row"><span class="data-key">Total Requests</span><span class="data-val">{metrics.get('total_requests',0)}</span></div>
      <div class="data-row"><span class="data-key">Failed Requests</span><span class="data-val">{metrics.get('failed_requests',0)}</span></div>
      <div class="data-row"><span class="data-key">Response Time</span><span class="data-val">{metrics.get('last_response_time_ms','—')} ms</span></div>
      <div class="data-row"><span class="data-key">Last Request</span><span class="data-val">{metrics.get('last_request_time','—')}</span></div>
      <div class="data-row"><span class="data-key">Last Error</span><span class="data-val" style="color:#FF6D6D;">{metrics.get('last_error','None') or 'None'}</span></div>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# RANKING ROW
# ─────────────────────────────────────────────

def render_ranking_row(rank: int, team_data: dict):
    name = team_data.get("team_name", "")
    flag_url = get_flag_url(name, team_data.get("team_crest", ""))
    strength = team_data.get("strength", 0)
    win_prob = team_data.get("win_tournament_prob", 0)
    adv_prob = team_data.get("advancement_prob", 0)
    group = team_data.get("group", "")
    pts = team_data.get("points", 0)

    medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(rank, f"#{rank}")

    st.markdown(f"""
    <div class="ranking-row">
      <div class="rank-number">{medal}</div>
      {flag_img(flag_url, 36)}
      <div style="flex:1;">
        <div class="rank-team-name">{name}</div>
        <div class="rank-meta">{group} · {pts} pts · Strength: {strength:.0f}</div>
      </div>
      <div style="text-align:right;">
        <div style="font-size:0.85rem;font-weight:800;color:#C9A227;">🏆 {win_prob:.2f}%</div>
        <div style="font-size:0.75rem;color:rgba(255,255,255,0.5);">Win tournament</div>
      </div>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# NO DATA PLACEHOLDER
# ─────────────────────────────────────────────

def no_data_card(message: str = "No data available", icon: str = "📭"):
    st.markdown(f"""
    <div class="glass-card" style="text-align:center;padding:3rem;">
      <div style="font-size:3rem;margin-bottom:0.75rem;">{icon}</div>
      <div style="font-size:1rem;color:rgba(255,255,255,0.6);">{message}</div>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# FORM BADGES INLINE
# ─────────────────────────────────────────────

def form_badges_html(form_list: list[str]) -> str:
    if not form_list:
        return "<span style='color:rgba(255,255,255,0.3);font-size:0.75rem;'>No data</span>"
    return "".join(
        f'<span class="form-badge form-{r.lower()}">{r}</span>'
        for r in form_list
    )