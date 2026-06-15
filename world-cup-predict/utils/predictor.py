"""
World Cup Predict - Prediction Engine
Generates data-driven predictions for World Cup matches.
No random numbers used. All predictions based on statistical analysis.
"""

from __future__ import annotations
import math
from typing import Any
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.calculations import (
    expected_goals,
    match_outcome_probabilities,
    form_score,
    goal_difference_factor,
    confidence_score,
    compute_team_strength,
    advancement_probability,
    tournament_win_probability,
    normalize_probabilities,
)


def _extract_team_stats(team_id: int, standings: list[dict]) -> dict:
    """Extract stats for a given team from standings data."""
    for group in standings:
        for entry in group.get("table", []):
            t = entry.get("team", {})
            if t.get("id") == team_id:
                return {
                    "played": entry.get("playedGames", 0),
                    "won": entry.get("won", 0),
                    "drawn": entry.get("draw", 0),
                    "lost": entry.get("lost", 0),
                    "goals_for": entry.get("goalsFor", 0),
                    "goals_against": entry.get("goalsAgainst", 0),
                    "goal_diff": entry.get("goalDifference", 0),
                    "points": entry.get("points", 0),
                    "group": group.get("group", ""),
                    "position": entry.get("position", 0),
                }
    return {
        "played": 0, "won": 0, "drawn": 0, "lost": 0,
        "goals_for": 0, "goals_against": 0, "goal_diff": 0,
        "points": 0, "group": "", "position": 0,
    }


def _recent_form(team_id: int, matches: list[dict], n: int = 5) -> list[str]:
    """Get last N results for a team as ['W','D','L']."""
    results = []
    finished = [
        m for m in matches
        if m.get("status") == "FINISHED"
        and (
            (m.get("homeTeam", {}).get("id") == team_id)
            or (m.get("awayTeam", {}).get("id") == team_id)
        )
    ]
    finished_sorted = sorted(
        finished,
        key=lambda m: m.get("utcDate", ""),
        reverse=True,
    )[:n]

    for m in finished_sorted:
        home_id = m.get("homeTeam", {}).get("id")
        score = m.get("score", {})
        full = score.get("fullTime", {})
        h_goals = full.get("home") if full.get("home") is not None else 0
        a_goals = full.get("away") if full.get("away") is not None else 0

        if team_id == home_id:
            if h_goals > a_goals:
                results.append("W")
            elif h_goals == a_goals:
                results.append("D")
            else:
                results.append("L")
        else:
            if a_goals > h_goals:
                results.append("W")
            elif a_goals == h_goals:
                results.append("D")
            else:
                results.append("L")
    return results


def predict_match(
    match: dict,
    standings: list[dict],
    all_matches: list[dict],
) -> dict:
    """
    Generate a full prediction for a single match.
    Returns a dict with all probabilities and metadata.
    """
    home_team = match.get("homeTeam", {})
    away_team = match.get("awayTeam", {})
    home_id = home_team.get("id", 0)
    away_id = away_team.get("id", 0)

    home_stats = _extract_team_stats(home_id, standings)
    away_stats = _extract_team_stats(away_id, standings)

    home_form = _recent_form(home_id, all_matches)
    away_form = _recent_form(away_id, all_matches)

    home_form_score = form_score(home_form)
    away_form_score = form_score(away_form)

    # Avg goals per game
    h_gf_avg = home_stats["goals_for"] / max(home_stats["played"], 1)
    h_ga_avg = home_stats["goals_against"] / max(home_stats["played"], 1)
    a_gf_avg = away_stats["goals_for"] / max(away_stats["played"], 1)
    a_ga_avg = away_stats["goals_against"] / max(away_stats["played"], 1)

    league_avg = 1.3

    # Expected goals with form modifier
    home_xg = expected_goals(
        h_gf_avg * (0.7 + 0.6 * home_form_score),
        a_ga_avg * (0.7 + 0.6 * (1 - away_form_score)),
        league_avg,
        home_advantage=1.1,
        is_home=True,
    )
    away_xg = expected_goals(
        a_gf_avg * (0.7 + 0.6 * away_form_score),
        h_ga_avg * (0.7 + 0.6 * (1 - home_form_score)),
        league_avg,
        home_advantage=1.0,
        is_home=False,
    )

    # Goal difference modifier
    home_gd_factor = goal_difference_factor(home_stats["goal_diff"])
    away_gd_factor = goal_difference_factor(away_stats["goal_diff"])
    home_xg = round(home_xg * home_gd_factor, 2)
    away_xg = round(away_xg * away_gd_factor, 2)

    home_win, draw, away_win = match_outcome_probabilities(home_xg, away_xg)

    # Blend with form-based probability
    form_home_win = max(0.05, min(0.9, home_form_score * 0.7 + 0.15))
    form_away_win = max(0.05, min(0.9, away_form_score * 0.7 + 0.15))
    form_draw = max(0.05, 1 - form_home_win - form_away_win)
    form_home_win, form_draw, form_away_win = normalize_probabilities(
        form_home_win, form_draw, form_away_win
    )

    alpha = 0.65  # weight for Poisson model
    beta = 0.35   # weight for form model
    blended_home = alpha * home_win + beta * form_home_win
    blended_draw = alpha * draw + beta * form_draw
    blended_away = alpha * away_win + beta * form_away_win
    blended_home, blended_draw, blended_away = normalize_probabilities(
        blended_home, blended_draw, blended_away
    )

    # Predicted score (round xG to nearest integer)
    pred_home_goals = max(0, round(home_xg))
    pred_away_goals = max(0, round(away_xg))

    # Confidence
    data_points = (
        home_stats["played"] + away_stats["played"] + len(home_form) + len(away_form)
    )
    form_consistency = abs(home_form_score - 0.5) + abs(away_form_score - 0.5)
    conf = confidence_score(
        data_points,
        form_consistency,
        (home_stats["played"] + away_stats["played"]) // 2,
    )

    # Favorite
    if blended_home > blended_away + 0.05:
        favorite = home_team.get("name", "Home")
        fav_prob = blended_home
    elif blended_away > blended_home + 0.05:
        favorite = away_team.get("name", "Away")
        fav_prob = blended_away
    else:
        favorite = "Draw likely"
        fav_prob = blended_draw

    return {
        "match_id": match.get("id"),
        "home_team": home_team.get("name", ""),
        "away_team": away_team.get("name", ""),
        "home_win_prob": round(blended_home * 100, 1),
        "draw_prob": round(blended_draw * 100, 1),
        "away_win_prob": round(blended_away * 100, 1),
        "home_xg": home_xg,
        "away_xg": away_xg,
        "predicted_home_goals": pred_home_goals,
        "predicted_away_goals": pred_away_goals,
        "predicted_score": f"{pred_home_goals} - {pred_away_goals}",
        "confidence": conf,
        "favorite": favorite,
        "favorite_prob": round(fav_prob * 100, 1),
        "home_form": home_form,
        "away_form": away_form,
        "home_form_score": round(home_form_score * 100, 1),
        "away_form_score": round(away_form_score * 100, 1),
        "home_stats": home_stats,
        "away_stats": away_stats,
        "date": match.get("utcDate", ""),
        "group": match.get("group", ""),
        "stage": match.get("stage", ""),
        "status": match.get("status", ""),
    }


def predict_all_upcoming(
    matches: list[dict],
    standings: list[dict],
    all_matches: list[dict],
) -> list[dict]:
    """Generate predictions for all upcoming/scheduled matches."""
    upcoming = [
        m for m in matches
        if m.get("status") in ("SCHEDULED", "TIMED", "IN_PLAY", "PAUSED", "HALFTIME")
    ]
    predictions = []
    for match in upcoming:
        try:
            pred = predict_match(match, standings, all_matches)
            predictions.append(pred)
        except Exception:
            continue
    return sorted(predictions, key=lambda p: p.get("date", ""))


def compute_team_strengths(standings: list[dict]) -> list[dict]:
    """
    Compute strength index for every team and return sorted list.
    """
    teams = []
    for group in standings:
        for entry in group.get("table", []):
            t = entry.get("team", {})
            played = entry.get("playedGames", 0)
            won = entry.get("won", 0)
            drawn = entry.get("draw", 0)
            lost = entry.get("lost", 0)
            gf = entry.get("goalsFor", 0)
            ga = entry.get("goalsAgainst", 0)
            strength = compute_team_strength(won, drawn, lost, gf, ga, played)
            teams.append({
                "team_id": t.get("id"),
                "team_name": t.get("name", ""),
                "team_crest": t.get("crest", ""),
                "group": group.get("group", ""),
                "position": entry.get("position", 0),
                "played": played,
                "won": won,
                "drawn": drawn,
                "lost": lost,
                "goals_for": gf,
                "goals_against": ga,
                "goal_diff": entry.get("goalDifference", 0),
                "points": entry.get("points", 0),
                "strength": strength,
            })

    all_strengths = [t["strength"] for t in teams]

    for t in teams:
        group_entries = [x for x in teams if x["group"] == t["group"]]
        group_avg = (
            sum(x["strength"] for x in group_entries) / len(group_entries)
            if group_entries else 50.0
        )
        t["advancement_prob"] = round(advancement_probability(t["strength"], group_avg) * 100, 1)
        t["win_tournament_prob"] = round(tournament_win_probability(t["strength"], all_strengths) * 100, 2)
        t["reach_final_prob"] = round(t["win_tournament_prob"] * 2.1, 2)
        t["reach_semi_prob"] = round(t["win_tournament_prob"] * 4.5, 2)

    return sorted(teams, key=lambda t: t["strength"], reverse=True)


def get_tournament_favorites(standings: list[dict], top_n: int = 10) -> list[dict]:
    """Return top N tournament favorites."""
    strengths = compute_team_strengths(standings)
    return strengths[:top_n]