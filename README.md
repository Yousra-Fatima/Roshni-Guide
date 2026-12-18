# Roshni-Guide
# Karachi Roshni Guide

A beginner-friendly, scalable **Streamlit** web app for Karachi electricity consumers—designed around a gentle-expert quiz, deterministic 2026 K-Electric / NEPRA diagnostic math, a non-K-Electric consumer warning gate, and a privacy-safe OpenAI-compatible (Groq / OpenAI) coach with a zero-cost fallback.

## Project Structure

```text
karachi-roshni-guide/
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── data/
│   └── ke_tariffs_2026.json
├── core/
│   ├── __init__.py
│   ├── quiz_engine.py
│   ├── ke_diagnostics.py
│   └── ai_coach.py
└── ui/
    ├── __init__.py
    └── theme.py
```

## Run Locally or on Streamlit Community Cloud

```bash
pip install -r requirements.txt
streamlit run app.py
```

Optional environment variables (see `.env.example`):
- `OPENAI_API_KEY`
- `OPENAI_BASE_URL` (e.g., `https://api.groq.com/openai/v1` or `https://api.openai.com/v1`)
- `AI_MODEL` (e.g., `llama-3.3-70b-versatile` or `gpt-4o-mini`)

