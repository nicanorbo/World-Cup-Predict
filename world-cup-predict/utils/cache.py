"""
World Cup Predict - Cache Management
"""

import streamlit as st
from datetime import datetime


def clear_all_caches():
    """Clear all cached data and force reload."""
    st.cache_data.clear()
    if "last_cleared" not in st.session_state:
        st.session_state.last_cleared = None
    st.session_state.last_cleared = datetime.now().isoformat()


def get_cache_info() -> dict:
    return {
        "last_cleared": st.session_state.get("last_cleared", "Never"),
        "status": "active",
    }