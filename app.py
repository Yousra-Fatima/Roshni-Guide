from dataclasses import asdict
import streamlit as st

from core.ai_coach import generate_gentle_brief
from core.ke_diagnostics import load_tariff_config, run_diagnosis
from core.quiz_engine import TOTAL_STEPS, init_quiz_state, reset_quiz
from ui.theme import apply_theme, render_disclaimer, render_hero

st.set_page_config(page_title="Karachi Roshni Guide", page_icon="⚡", layout="centered")
apply_theme()
init_quiz_state()

tariff = load_tariff_config()
render_hero(tariff["as_of_date"])

step = st.session_state.quiz_step
ans = st.session_state.quiz_answers

st.progress(min(step, TOTAL_STEPS) / TOTAL_STEPS, text=f"Step {min(step, TOTAL_STEPS)} of {TOTAL_STEPS}")

if step == 1:
    st.markdown('<div class="roshni-card">', unsafe_allow_html=True)
    st.subheader("1. Are you a K-Electric consumer?")
    ke_choice = st.radio(
        "Utility check",
        ["Yes, K-Electric (Karachi)", "No, another DISCO / utility"],
        index=0 if ans.get("is_ke_consumer", True) else 1,
    )
    ans["is_ke_consumer"] = ke_choice.startswith("Yes")

    if not ans["is_ke_consumer"]:
        providers = ["LESCO", "IESCO", "MEPCO", "FESCO", "GEPCO", "HESCO", "SEPCO", "Other / Unsure"]
        ans["utility_provider"] = st.selectbox(
            "Which utility bills you?",
            providers,
            index=providers.index(ans["utility_provider"]) if ans.get("utility_provider") in providers else len(providers) - 1,
        )
        st.warning(
            "Heads up: This app is designed for **K-Electric** consumers. "
            "Because tariff slabs, ToU windows, and fixed-charge rules differ for other utilities, "
            "your results may be inaccurate."
        )
    else:
        ans["utility_provider"] = "K-Electric (Karachi)"

    st.divider()
    st.subheader("Who is this checkup for?")
    types = ["Home / Apartment", "Shop / Office (Commercial)", "Factory / Warehouse (Industrial)"]
    ans["consumer_type"] = st.radio("Consumer category", types, index=types.index(ans["consumer_type"]))
    ans["language"] = st.segmented_control("Summary language", ["English", "Roman Urdu"], default=ans["language"]) or "English"
    if ans["consumer_type"] == "Home / Apartment":
        ans["is_tou_domestic"] = st.checkbox("Domestic ToU meter", value=ans["is_tou_domestic"])
        ans["rolling_6m_protected"] = st.checkbox("6-month rolling protected history confirmed", value=ans["rolling_6m_protected"])
    if st.button("Continue →", type="primary"):
        st.session_state.quiz_step = 2
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

elif step == 2:
    st.markdown('<div class="roshni-card">', unsafe_allow_html=True)
    st.subheader("2. Power setup & prosumer era")
    setups = ["K-Electric Only", "Solar (No Battery)", "Hybrid Solar + Battery", "KE + Generator / UPS"]
    ans["setup"] = st.radio("Current setup", setups, index=setups.index(ans["setup"]))
    if "Solar" in ans["setup"]:
        eras = ["Before Feb 9, 2026 (Net Metering)", "On/after Feb 9, 2026 (Net Billing)", "Planning to install"]
        idx = eras.index(ans["solar_era"]) if ans["solar_era"] in eras else 1
        ans["solar_era"] = st.radio("Solar approval era", eras, index=idx)
    c1, c2 = st.columns(2)
    if c1.button("← Back"):
        st.session_state.quiz_step = 1
        st.rerun()
    if c2.button("Continue →", type="primary"):
        st.session_state.quiz_step = 3
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

elif step == 3:
    st.markdown('<div class="roshni-card">', unsafe_allow_html=True)
    st.subheader("3. Usage, sanctioned load & outages")
    ans["monthly_units"] = st.number_input("Approx. monthly units (kWh)", 20, 250000, int(ans["monthly_units"]), 25)
    ans["sanctioned_load_kw"] = st.number_input("Sanctioned load (kW)", 0.5, 10000.0, float(ans["sanctioned_load_kw"]), 0.5)
    outages = ["None (0 hrs)", "Light (1–2 hrs)", "Moderate (3–4 hrs)", "Heavy (5+ hrs)"]
    ans["outage_band"] = st.select_slider("Daily outage exposure", options=outages, value=ans["outage_band"])

    with st.expander("Optional bill details (MDI & Power Factor)"):
        ans["mdi_kw"] = st.number_input("Recorded MDI (kW)", 0.0, 10000.0, float(ans["mdi_kw"]), 1.0)
        ans["power_factor"] = st.slider("Average Power Factor", 0.0, 1.0, float(ans["power_factor"]), 0.01)

    c1, c2 = st.columns(2)
    if c1.button("← Back"):
        st.session_state.quiz_step = 2
        st.rerun()
    if c2.button("See My Diagnosis →", type="primary"):
        st.session_state.quiz_step = 4
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

else:
    if not ans.get("is_ke_consumer", True):
        st.warning(
            f"Results may be inaccurate: you selected **{ans.get('utility_provider', 'another utility')}**, "
            "but these calculations use K-Electric assumptions."
        )

    diag = run_diagnosis(ans, tariff)
    diag_dict = asdict(diag)
    badge_cls = "roshni-badge roshni-amber" if diag.severity != "ok" else "roshni-badge"

    st.markdown(
        f"""
        <div class="roshni-card">
          <div class="{badge_cls}">{diag.regime_label} • Confidence: {diag.confidence}</div>
          <h3 style="margin:0 0 0.4rem 0; color:#0F4C5C;">{diag.headline}</h3>
          <p style="margin:0;"><strong>First step:</strong> {diag.primary_action}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    m1, m2, m3 = st.columns(3)
    m1.metric("Est. Fixed Floor", f"PKR {diag.est_fixed_charge_pkr:,}/mo")
    m2.metric("PF Penalty Risk", f"PKR {diag.est_pf_penalty_pkr:,}/mo")
    m3.metric("Focus Scale", f"PKR {diag.est_monthly_focus_pkr:,}/mo")

    st.markdown('<div class="roshni-card">', unsafe_allow_html=True)
    st.subheader("Gentle Expert Checklist")
    brief = generate_gentle_brief(ans, diag_dict)
    st.markdown(brief)
    st.download_button("Download Action Note (.txt)", data=brief, file_name="roshni_action_plan.txt")
    st.markdown("</div>", unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    if c1.button("← Adjust Answers"):
        st.session_state.quiz_step = 3
        st.rerun()
    if c2.button("Start Fresh Quiz"):
        reset_quiz()
        st.rerun()

render_disclaimer(tariff["as_of_date"])
