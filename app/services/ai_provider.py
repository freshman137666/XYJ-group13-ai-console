from __future__ import annotations

import json

import httpx

from app.config import get_settings


settings = get_settings()


def generate_operations_brief(system_prompt: str, user_prompt: str, fallback: dict) -> dict:
    if settings.ai_provider == "mock" or not settings.ai_api_key:
        return fallback

    if settings.ai_provider == "openai":
        return _call_openai(system_prompt, user_prompt, fallback)

    return fallback


def _call_openai(system_prompt: str, user_prompt: str, fallback: dict) -> dict:
    headers = {
        "Authorization": f"Bearer {settings.ai_api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": settings.ai_model,
        "temperature": settings.ai_temperature,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    try:
        with httpx.Client(timeout=30.0) as client:
            response = client.post(f"{settings.ai_base_url}/chat/completions", headers=headers, json=payload)
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"]
            parsed = json.loads(content)
            if isinstance(parsed, dict):
                return parsed
    except Exception:
        return fallback
    return fallback
