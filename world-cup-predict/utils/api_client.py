"""
World Cup Predict - API Client
Handles all requests to football-data.org with error handling.
"""

import requests
import time
import logging
from datetime import datetime
import streamlit as st
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import API_KEY, BASE_URL, COMPETITION_ID, CACHE_TTL

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Track API metrics in session state
def _init_metrics():
    if "api_metrics" not in st.session_state:
        st.session_state.api_metrics = {
            "total_requests": 0,
            "failed_requests": 0,
            "last_request_time": None,
            "last_response_time_ms": None,
            "api_status": "unknown",
            "last_error": None,
        }

def _get_headers():
    return {"X-Auth-Token": API_KEY}

def _make_request(endpoint: str, params: dict = None) -> dict | None:
    _init_metrics()
    url = f"{BASE_URL}{endpoint}"
    start = time.time()
    st.session_state.api_metrics["total_requests"] += 1
    st.session_state.api_metrics["last_request_time"] = datetime.now().isoformat()

    try:
        response = requests.get(
            url,
            headers=_get_headers(),
            params=params or {},
            timeout=10,
        )
        elapsed_ms = int((time.time() - start) * 1000)
        st.session_state.api_metrics["last_response_time_ms"] = elapsed_ms

        if response.status_code == 200:
            st.session_state.api_metrics["api_status"] = "online"
            return response.json()
        elif response.status_code == 429:
            st.session_state.api_metrics["api_status"] = "rate_limited"
            st.session_state.api_metrics["last_error"] = "Rate limit reached. Please wait."
            logger.warning("Rate limit hit for %s", url)
            return None
        elif response.status_code == 403:
            st.session_state.api_metrics["api_status"] = "auth_error"
            st.session_state.api_metrics["last_error"] = "Invalid API key."
            logger.error("Auth error for %s", url)
            return None
        elif response.status_code == 404:
            st.session_state.api_metrics["last_error"] = f"Resource not found: {endpoint}"
            return None
        else:
            st.session_state.api_metrics["api_status"] = "error"
            st.session_state.api_metrics["last_error"] = f"HTTP {response.status_code}"
            logger.error("HTTP %s for %s", response.status_code, url)
            return None

    except requests.exceptions.Timeout:
        st.session_state.api_metrics["api_status"] = "timeout"
        st.session_state.api_metrics["failed_requests"] += 1
        st.session_state.api_metrics["last_error"] = "Request timed out."
        logger.error("Timeout for %s", url)
        return None
    except requests.exceptions.ConnectionError:
        st.session_state.api_metrics["api_status"] = "offline"
        st.session_state.api_metrics["failed_requests"] += 1
        st.session_state.api_metrics["last_error"] = "Connection failed. Check internet."
        logger.error("Connection error for %s", url)
        return None
    except Exception as e:
        st.session_state.api_metrics["api_status"] = "error"
        st.session_state.api_metrics["failed_requests"] += 1
        st.session_state.api_metrics["last_error"] = str(e)
        logger.error("Unexpected error for %s: %s", url, e)
        return None


@st.cache_data(ttl=CACHE_TTL)
def get_competition_info(competition_id: int = COMPETITION_ID) -> dict | None:
    data = _make_request(f"/competitions/{competition_id}")
    return data


@st.cache_data(ttl=CACHE_TTL)
def get_matches(competition_id: int = COMPETITION_ID, status: str = None) -> list[dict]:
    params = {}
    if status:
        params["status"] = status
    data = _make_request(f"/competitions/{competition_id}/matches", params=params)
    if data and "matches" in data:
        return data["matches"]
    return []


@st.cache_data(ttl=CACHE_TTL)
def get_standings(competition_id: int = COMPETITION_ID) -> list[dict]:
    data = _make_request(f"/competitions/{competition_id}/standings")
    if data and "standings" in data:
        return data["standings"]
    return []


@st.cache_data(ttl=CACHE_TTL)
def get_teams(competition_id: int = COMPETITION_ID) -> list[dict]:
    data = _make_request(f"/competitions/{competition_id}/teams")
    if data and "teams" in data:
        return data["teams"]
    return []


@st.cache_data(ttl=60)
def get_live_matches(competition_id: int = COMPETITION_ID) -> list[dict]:
    """Live matches with short cache."""
    data = _make_request(
        f"/competitions/{competition_id}/matches",
        params={"status": "IN_PLAY,PAUSED,HALFTIME"},
    )
    if data and "matches" in data:
        return data["matches"]
    return []


@st.cache_data(ttl=CACHE_TTL)
def get_team_matches(team_id: int, limit: int = 10) -> list[dict]:
    data = _make_request(f"/teams/{team_id}/matches", params={"limit": limit})
    if data and "matches" in data:
        return data["matches"]
    return []


@st.cache_data(ttl=CACHE_TTL)
def get_team_info(team_id: int) -> dict | None:
    return _make_request(f"/teams/{team_id}")


@st.cache_data(ttl=CACHE_TTL)
def get_match_info(match_id: int) -> dict | None:
    return _make_request(f"/matches/{match_id}")


def get_api_metrics() -> dict:
    _init_metrics()
    return st.session_state.api_metrics


def check_api_health() -> dict:
    """Quick health check."""
    start = time.time()
    data = _make_request(f"/competitions/{COMPETITION_ID}")
    elapsed = int((time.time() - start) * 1000)
    if data:
        return {"status": "online", "response_ms": elapsed}
    return {"status": "offline", "response_ms": elapsed}