"""
World Cup Predict - Statistical Calculations
Pure math/stats functions used by the prediction engine.
"""

import math
import numpy as np
from typing import Optional


def poisson_probability(lam: float, k: int) -> float:
    """P(X = k) for Poisson distribution."""
    if lam <= 0:
        return 1.0 if k == 0 else 0.0
    return (math.exp(-lam) * (lam ** k)) / math.factorial(k)


def match_outcome_probabilities(
    home_xg: float, away_xg: float, max_goals: int = 8
) -> tuple[float, float, float]:
    """
    Calculate home win / draw / away win probabilities
    using independent Poisson distributions for each team.
    Returns (home_win, draw, away_win).
    """
    home_win = 0.0
    draw = 0.0
    away_win = 0.0

    for h in range(max_goals + 1):
        p_home = poisson_probability(home_xg, h)
        for a in range(max_goals + 1):
            p_away = poisson_probability(away_xg, a)
            joint = p_home * p_away
            if h > a:
                home_win += joint
            elif h == a:
                draw += joint
            else:
                away_win += joint

    total = home_win + draw + away_win
    if total > 0:
        home_win /= total
        draw /= total
        away_win /= total

    return round(home_win, 4), round(draw, 4), round(away_win, 4)


def expected_goals(
    goals_scored: float,
    goals_conceded_by_opponent: float,
    league_avg_goals: float = 1.3,
    home_advantage: float = 1.1,
    is_home: bool = True,
) -> float:
    """
    Estimate expected goals for a team in a match.
    Based on attack strength vs opponent defense relative to league average.
    """
    attack_strength = goals_scored / max(league_avg_goals, 0.01)
    defense_strength = goals_conceded_by_opponent / max(league_avg_goals, 0.01)
    xg = league_avg_goals * attack_strength * defense_strength
    if is_home:
        xg *= home_advantage
    return max(0.1, round(xg, 3))


def form_score(results: list[str]) -> float:
    """
    Convert last N results ('W','D','L') to a 0-1 form score.
    More recent results weighted more heavily.
    """
    if not results:
        return 0.5
    weights = [1.5 ** i for i in range(len(results))]
    total_weight = sum(weights)
    score = 0.0
    for i, result in enumerate(results):
        if result == "W":
            score += 3 * weights[i]
        elif result == "D":
            score += 1 * weights[i]
        # L adds 0
    max_possible = 3 * total_weight
    return round(score / max_possible, 4) if max_possible > 0 else 0.5


def goal_difference_factor(gd: int) -> float:
    """
    Convert goal difference to a multiplicative factor (0.8 – 1.2).
    """
    factor = 1.0 + (gd * 0.01)
    return round(max(0.8, min(1.2, factor)), 4)


def confidence_score(
    data_points: int,
    form_consistency: float,
    matches_played: int,
) -> float:
    """
    Compute prediction confidence (0-100).
    More data = higher confidence.
    """
    data_score = min(data_points / 20, 1.0) * 40
    form_score_val = form_consistency * 30
    matches_score = min(matches_played / 10, 1.0) * 30
    raw = data_score + form_score_val + matches_score
    return round(min(max(raw, 5.0), 98.0), 1)


def elo_win_probability(elo_home: float, elo_away: float, home_adv: float = 50.0) -> float:
    """
    Elo-based win probability for home team.
    """
    diff = (elo_home + home_adv) - elo_away
    prob = 1.0 / (1.0 + 10 ** (-diff / 400))
    return round(prob, 4)


def normalize_probabilities(home: float, draw: float, away: float) -> tuple[float, float, float]:
    """Ensure probabilities sum to 1."""
    total = home + draw + away
    if total == 0:
        return 0.33, 0.34, 0.33
    return round(home / total, 4), round(draw / total, 4), round(away / total, 4)


def weighted_average(values: list[float], weights: list[float]) -> float:
    if not values or not weights or len(values) != len(weights):
        return 0.0
    total_w = sum(weights)
    if total_w == 0:
        return 0.0
    return sum(v * w for v, w in zip(values, weights)) / total_w


def compute_team_strength(
    wins: int,
    draws: int,
    losses: int,
    goals_for: int,
    goals_against: int,
    matches_played: int,
) -> float:
    """
    Composite team strength index (0-100).
    """
    if matches_played == 0:
        return 50.0
    points = (wins * 3 + draws) / (matches_played * 3)
    gf_rate = goals_for / max(matches_played, 1)
    ga_rate = goals_against / max(matches_played, 1)
    gd_factor = (gf_rate - ga_rate + 5) / 10  # normalize around 0.5

    strength = (points * 60) + (gd_factor * 40)
    return round(min(max(strength, 0), 100), 2)


def advancement_probability(strength: float, group_avg_strength: float) -> float:
    """
    Estimate probability of advancing from group stage.
    """
    if group_avg_strength == 0:
        return 0.5
    ratio = strength / group_avg_strength
    prob = 1 / (1 + math.exp(-2 * (ratio - 1)))
    return round(min(max(prob, 0.05), 0.97), 4)


def tournament_win_probability(strength: float, all_strengths: list[float]) -> float:
    """
    Estimate probability of winning the tournament.
    Simple Bradley-Terry inspired model.
    """
    if not all_strengths:
        return 0.0
    total = sum(max(s, 1) for s in all_strengths)
    return round(max(strength, 1) / total, 4)