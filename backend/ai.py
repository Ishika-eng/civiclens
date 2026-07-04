"""Gemini wrapper with a graceful offline fallback.

If GEMINI_API_KEY is set, uses the google-generativeai SDK (Gemini). Otherwise
every helper returns a deterministic, template-based response so the whole app
still runs and demos offline.
"""
import json
import os

API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

_model = None
_enabled = False

if API_KEY:
    try:
        import google.generativeai as genai

        genai.configure(api_key=API_KEY)
        _model = genai.GenerativeModel(MODEL)
        _enabled = True
    except Exception as e:  # pragma: no cover - depends on env
        print(f"[ai] Gemini disabled ({e}); using offline fallback.")


def enabled() -> bool:
    return _enabled


def generate(prompt: str, system: str = "", temperature: float = 0.3) -> str:
    """Free-form generation. Returns '' if Gemini is unavailable."""
    if not _enabled:
        return ""
    try:
        full = (system + "\n\n" + prompt) if system else prompt
        resp = _model.generate_content(
            full, generation_config={"temperature": temperature}
        )
        return (resp.text or "").strip()
    except Exception as e:  # pragma: no cover
        print(f"[ai] generate failed: {e}")
        return ""


def generate_json(prompt: str, system: str = "") -> dict:
    """Ask for JSON and parse it. Returns {} on failure."""
    raw = generate(prompt, system=system, temperature=0.1)
    if not raw:
        return {}
    raw = raw.strip()
    if raw.startswith("```"):
        raw = raw.split("```", 2)[1]
        if raw.lstrip().startswith("json"):
            raw = raw.lstrip()[4:]
    try:
        return json.loads(raw)
    except Exception:
        # try to locate a JSON object
        start, end = raw.find("{"), raw.rfind("}")
        if start != -1 and end != -1:
            try:
                return json.loads(raw[start : end + 1])
            except Exception:
                return {}
        return {}
