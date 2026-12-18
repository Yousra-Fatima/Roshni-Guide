import json
from dataclasses import dataclass
from pathlib import Path

TARIFF_PATH = Path(__file__).resolve().parent.parent / "data" / "ke_tariffs_2026.json"


@dataclass
class Diagnosis:
    headline: str
    severity: str
    confidence: str
    regime_label: str
    primary_action: str
    secondary_tips: list[str]
    est_fixed_charge_pkr: int
    est_pf_penalty_pkr: int
    est_monthly_focus_pkr: int


def load_tariff_config() -> dict:
    """Loads the versioned K-Electric rule config."""
    return json.loads(TARIFF_PATH.read_text(encoding="utf-8"))


def run_diagnosis(answers: dict, tariff: dict | None = None) -> Diagnosis:
    """Deterministic diagnostic engine (no LLM math)."""
    cfg = tariff or load_tariff_config()

    is_ke_consumer = bool(answers.get("is_ke_consumer", True))
    utility_provider = answers.get("utility_provider", "K-Electric (Karachi)")
    ctype = answers.get("consumer_type", "Home / Apartment")
    setup = answers.get("setup", "K-Electric Only")
    solar_era = answers.get("solar_era", "On/after Feb 9, 2026 (Net Billing)")
    is_tou_domestic = bool(answers.get("is_tou_domestic", False))
    rolling_protected = bool(answers.get("rolling_6m_protected", True))
    units = float(answers.get("monthly_units", 350))
    sanctioned_kw = max(0.5, float(answers.get("sanctioned_load_kw", 5.0)))
    outages = answers.get("outage_band", "Light (1–2 hrs)")
    mdi = float(answers.get("mdi_kw", 0.0))
    pf = float(answers.get("power_factor", 0.92))

    pf_threshold = float(cfg["pf_threshold"])
    pf_rate = float(cfg["pf_penalty_rate_per_pct_below"])
    duty_rate = float(cfg["electricity_duty_rate"].get(ctype, 0.015))
    gst_rate = float(cfg["gst_rate"])
    tax_mult = 1.0 + duty_rate + gst_rate

    has_solar = "Solar" in setup
    is_net_billing = has_solar and ("Net Billing" in solar_era or "Planning" in solar_era)
    regime_label = (
        "Net Billing (Prosumer 2026)"
        if is_net_billing
        else ("Legacy Net Metering" if has_solar else "Standard Tariff")
    )

    has_optional_meter = mdi > 0 or has_solar
    confidence = "Medium" if has_optional_meter else "Starter Estimate"

    if ctype != "Home / Apartment":
        mdi_rate = float(cfg["ci_mdi_rate_pkr_per_kw"])
        floor_kw = sanctioned_kw * float(cfg["ci_mdi_floor_ratio"])
        billable_mdi = max(floor_kw, mdi if mdi > 0 else floor_kw)
        base_fixed = billable_mdi * mdi_rate

        pf_pct_below = max(0.0, (pf_threshold - pf) * 100.0) if pf > 0 else 0.0
        pf_mult = pf_pct_below * pf_rate
        pf_penalty_base = base_fixed * pf_mult
        pf_penalty_pkr = int(round(pf_penalty_base * tax_mult))
        est_fixed_pkr = int(round((base_fixed + pf_penalty_base) * tax_mult))

        tips = [
            f"Billable MDI floor is {billable_mdi:.1f} kW (max of {cfg['ci_mdi_floor_ratio']*100:.0f}% sanctioned load or recorded MDI).",
            "Stagger compressors, chillers, and induction loads so 15-minute spikes do not ratchet your fixed charge.",
        ]
        if is_net_billing:
            tips.append("Under Net Billing, prioritize daytime self-consumption and battery storage over export credits.")
        if "Heavy" in outages or "Moderate" in outages:
            tips.append("Compare partial-load generator fuel burn against BESS reserve cost before expanding backup.")

        severity = "alert" if pf_penalty_pkr > 0 else "watch"
        headline = (
            f"PF {pf:.2f} adds ~{pf_mult*100:.1f}% fixed-charge penalty risk"
            if pf_penalty_pkr > 0
            else "Focus on MDI floor discipline & peak-window dispatch"
        )
        primary_action = "Audit 15-minute MDI peaks and verify capacitor-bank switching before adding capacity."
        focus_pkr = max(est_fixed_pkr, pf_penalty_pkr)
    else:
        tou_rate = float(cfg["domestic_tou_fixed_pkr_per_kw"])
        tou_floor_kw = max(sanctioned_kw * float(cfg["domestic_tou_mdi_floor_ratio"]), mdi)
        est_fixed_pkr = int(round(tou_floor_kw * tou_rate * tax_mult)) if is_tou_domestic else 0
        pf_penalty_pkr = 0

        tips = []
        if is_net_billing:
            tips.append("Under 2026 Net Billing, shift AC/EV/pump loads into solar hours rather than relying on export offsets.")
        elif has_solar:
            tips.append("Legacy Net Metering is active for your approval era—avoid changes that could void your agreement.")

        if is_tou_domestic:
            tips.append(
                f"ToU domestic fixed charges use the higher of 50% sanctioned load or MDI ({tou_floor_kw:.1f} kW est. incl. duty/GST)."
            )

        threshold = int(cfg["protected_unit_threshold"])
        if not has_solar and not is_tou_domestic and (threshold - 30) <= units <= (threshold + 35):
            reason = "rolling 6-month history is not yet confirmed" if not rolling_protected else "you are near the slab cliff"
            tips.insert(0, f"Protected-status watch: {reason} around {threshold} units.")
            headline = f"Near the {threshold}-unit slab edge"
            severity = "alert"
            primary_action = "Reduce non-essential evening loads to protect your slab buffer before billing closes."
            focus_pkr = max(4500, est_fixed_pkr)
        else:
            if "Heavy" in outages or "Moderate" in outages:
                tips.insert(0, "Reserve battery SoC before peak/outage windows so evening usage does not leave you dark.")
            if not tips:
                tips.append("Shift heavy thermal appliances outside ToU peak windows and compare itemized vendor warranties.")
            headline = "Optimize peak-hour shifting & solar/battery alignment"
            severity = "watch" if units > 300 or is_net_billing else "ok"
            primary_action = "Match appliance timing to your tariff regime before buying extra hardware."
            focus_pkr = max(int(units * 18), est_fixed_pkr) if units > 300 else max(2500, est_fixed_pkr)

    if not is_ke_consumer:
        confidence = "Low (Non-KE Warning)"
        severity = "alert"
        headline = f"Non-K-Electric estimate ({utility_provider}) — results may be inaccurate"
        tips.insert(
            0,
            f"Calibrated for K-Electric; {utility_provider} slabs, ToU windows, and MDI/PF formulas differ.",
        )

    return Diagnosis(
        headline=headline,
        severity=severity,
        confidence=confidence,
        regime_label=regime_label,
        primary_action=primary_action,
        secondary_tips=tips[:3],
        est_fixed_charge_pkr=est_fixed_pkr,
        est_pf_penalty_pkr=pf_penalty_pkr,
        est_monthly_focus_pkr=focus_pkr,
    )
