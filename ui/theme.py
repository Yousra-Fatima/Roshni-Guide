import streamlit as st

THEME_CSS = """
<style>
  @keyframes fadeSlideUp {
    from { opacity: 0; transform: translateY(10px); }
    to   { opacity: 1; transform: translateY(0); }
  }
  @keyframes gentlePulse {
    0%, 100% { transform: scale(1); opacity: 0.92; }
    50%      { transform: scale(1.06); opacity: 1; }
  }

  .stApp {
    background: linear-gradient(180deg, #F4F7FA 0%, #EEF3F7 100%);
    color: #16242B;
  }
  .roshni-card {
    background: #FFFFFF;
    border: 1px solid #DCE5EC;
    border-radius: 16px;
    padding: 1.25rem 1.4rem;
    box-shadow: 0 8px 24px rgba(15, 76, 92, 0.06);
    animation: fadeSlideUp 0.45s ease-out both;
    margin-bottom: 1rem;
  }
  .roshni-badge {
    display: inline-block;
    background: #E6F2F4;
    color: #0F4C5C;
    font-weight: 600;
    font-size: 0.82rem;
    padding: 0.25rem 0.7rem;
    border-radius: 999px;
    margin-bottom: 0.5rem;
  }
  .roshni-amber {
    background: #FEF3C7;
    color: #92400E;
  }
  .pulse-dot {
    display: inline-block;
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #D97706;
    margin-right: 8px;
    animation: gentlePulse 2.2s ease-in-out infinite;
  }
  .stButton > button {
    border-radius: 10px;
    font-weight: 600;
    transition: transform 0.15s ease, box-shadow 0.15s ease;
  }
  .stButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(15, 76, 92, 0.14);
  }
</style>
"""


def apply_theme() -> None:
    """Applies the daylight palette and entrance animations."""
    st.markdown(THEME_CSS, unsafe_allow_html=True)


def render_hero(as_of_date: str) -> None:
    """Renders the calm, expert-guided header card."""
    st.markdown(
        f"""
        <div class="roshni-card">
          <div class="roshni-badge"><span class="pulse-dot"></span>Karachi Energy Guide • Tariff Config: {as_of_date}</div>
          <h2 style="margin:0 0 0.35rem 0; color:#0F4C5C;">Calm clarity for your electricity bill</h2>
          <p style="margin:0; color:#475569; line-height:1.55;">
            Answer 4 quick questions—including your utility check, solar approval era, and load details—to
            spot slab edges, net-billing trade-offs, MDI floors, and power-factor penalties.
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_disclaimer(as_of_date: str) -> None:
    """Displays advisory boundaries and safety guidance."""
    st.caption(
        f"Advisory estimate only (config as of {as_of_date}): K-Electric SROs, FCA/QTA, ToU windows, "
        "and MDI/PF rules can change. Verify final charges on your printed bill and consult a licensed "
        "electrician before modifying wiring or switchgear."
    )
