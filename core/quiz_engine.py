import streamlit as st

TOTAL_STEPS = 4

DEFAULT_ANSWERS = {
    "is_ke_consumer": True,
    "utility_provider": "K-Electric (Karachi)",
    "consumer_type": "Home / Apartment",
    "setup": "K-Electric Only",
    "solar_era": "On/after Feb 9, 2026 (Net Billing)",
    "is_tou_domestic": False,
    "rolling_6m_protected": True,
    "monthly_units": 350,
    "sanctioned_load_kw": 5.0,
    "outage_band": "Light (1–2 hrs)",
    "mdi_kw": 0.0,
    "power_factor": 0.92,
    "language": "English",
}


def init_quiz_state() -> None:
    """Initializes quiz step and answer defaults across reruns."""
    if "quiz_step" not in st.session_state:
        st.session_state.quiz_step = 1
    if "quiz_answers" not in st.session_state:
        st.session_state.quiz_answers = dict(DEFAULT_ANSWERS)


def reset_quiz() -> None:
    """Resets the quiz back to Step 1."""
    st.session_state.quiz_step = 1
    st.session_state.quiz_answers = dict(DEFAULT_ANSWERS)
