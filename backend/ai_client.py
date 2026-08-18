"""
ai_client.py
------------
Thin wrapper around the Google Gemini SDK used by every prompt module.
Centralizes: model selection, JSON-only enforcement, retry-on-bad-json,
and error handling so app.py stays clean.

(This project originally targeted the Anthropic API; this version calls
Google's Gemini API instead. The prompt library in /prompts is provider-
agnostic and required no changes.)
"""

import os
import json
import re
import google.generativeai as genai

_configured = False


def _configure():
    global _configured
    if not _configured:
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError(
                "GEMINI_API_KEY is not set. Copy backend/.env.example to backend/.env "
                "and add your key from https://aistudio.google.com/app/apikey"
            )
        genai.configure(api_key=api_key)
        _configured = True


MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash")


def _strip_code_fences(text: str) -> str:
    text = text.strip()
    text = re.sub(r"^```(json)?", "", text).strip()
    text = re.sub(r"```$", "", text).strip()
    return text


def call_structured(system_prompt: str, user_prompt: str, max_tokens: int = 2000, retries: int = 1) -> dict:
    """
    Calls Gemini with a system+user prompt that requests JSON-only output,
    and safely parses the result. Retries once with a stricter reminder if
    the first response isn't valid JSON.
    """
    _configure()
    model = genai.GenerativeModel(model_name=MODEL, system_instruction=system_prompt)

    last_error = None
    prompt = user_prompt

    for attempt in range(retries + 1):
        response = model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                max_output_tokens=max_tokens,
                temperature=0.4,
                response_mime_type="application/json",
            ),
        )

        text = (response.text or "").strip()
        cleaned = _strip_code_fences(text)
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as e:
            last_error = e
            prompt = (
                user_prompt
                + "\n\nIMPORTANT: Your previous response was not valid JSON. "
                  "Respond with ONLY a valid JSON object, no other text."
            )

    raise ValueError(f"Model did not return valid JSON after {retries + 1} attempts: {last_error}")
