import json
import os
from openai import OpenAI


def _fallback_brief(answers: dict, diagnosis: dict) -> str:
    """Zero-cost fallback when no API key is configured."""
    lang = answers.get("language", "English")
    ke_note = (
        ""
        if answers.get("is_ke_consumer", True)
        else f" (Note: {answers.get('utility_provider', 'non-KE utility')} may differ.)"
    )
    if lang == "Roman Urdu":
        return (
            f"• **Regime:** {diagnosis['regime_label']}{ke_note}\n"
            f"• **Pehla qadam:** {diagnosis['primary_action']}\n"
            f"• **PF penalty estimate:** ~PKR {diagnosis['est_pf_penalty_pkr']:,}/mo (Confidence: {diagnosis['confidence']})"
        )
    bullets = "\n".join(f"• {t}" for t in diagnosis["secondary_tips"][:2])
    return (
        f"• **Regime:** {diagnosis['regime_label']}{ke_note}\n"
        f"• **First step:** {diagnosis['primary_action']}\n"
        f"{bullets}"
    )


def generate_gentle_brief(answers: dict, diagnosis: dict) -> str:
    """Calls an OpenAI-compatible endpoint (Groq or OpenAI) with PII stripped."""
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        return _fallback_brief(answers, diagnosis)

    base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").strip()
    model = os.getenv("AI_MODEL", "gpt-4o-mini").strip()

    safe_payload = {
        "is_ke_consumer": answers.get("is_ke_consumer", True),
        "utility_provider": answers.get("utility_provider", "K-Electric (Karachi)"),
        "consumer_type": answers.get("consumer_type"),
        "regime_label": diagnosis.get("regime_label"),
        "is_tou_domestic": answers.get("is_tou_domestic"),
        "outage_band": answers.get("outage_band"),
        "language": answers.get("language", "English"),
        "diagnosis": diagnosis,
    }

    client = OpenAI(api_key=api_key, base_url=base_url)
    prompt = (
        "Act as a calm Karachi energy advisor. Write 3 short WhatsApp bullets in the requested language. "
        "If is_ke_consumer is false, briefly note results may be inaccurate for non-KE utilities. "
        "Do NOT invent tariffs, SRO numbers, or PKR figures beyond the JSON.\n"
        f"Data: {json.dumps(safe_payload)}"
    )

    try:
        resp = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.25,
            max_tokens=220,
        )
        return resp.choices[0].message.content.strip()
    except Exception:
        return _fallback_brief(answers, diagnosis)
