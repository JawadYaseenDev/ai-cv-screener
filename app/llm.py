"""Minimal OpenAI-compatible chat client (works with Groq, OpenAI, OpenRouter, Gemini's OpenAI endpoint)."""
import json
import os
import time

import httpx


class LLMError(RuntimeError):
    pass


def chat_json(system: str, user: str, *, temperature: float = 0.0, retries: int = 6) -> tuple[dict, dict]:
    """Send a chat request that must return a JSON object. Returns (parsed_json, usage_info)."""
    base_url = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1").rstrip("/")
    api_key = os.getenv("LLM_API_KEY")
    model = os.getenv("LLM_MODEL", "openai/gpt-oss-120b")
    if not api_key:
        raise LLMError("LLM_API_KEY is not set. Copy .env.example to .env and add your key.")

    payload = {
        "model": model,
        "temperature": temperature,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    }
    headers = {"Authorization": f"Bearer {api_key}"}
    last_err = None
    for attempt in range(retries):
        t0 = time.perf_counter()
        try:
            r = httpx.post(f"{base_url}/chat/completions", json=payload, headers=headers, timeout=60)
            if r.status_code == 429:  # rate limited (free tiers): wait as long as the API asks, then retry
                wait = float(r.headers.get("retry-after", 0) or 0) or 5 * (attempt + 1)
                time.sleep(min(wait + 0.5, 60))
                last_err = LLMError(f"Rate limited: {r.text[:200]}")
                continue
            r.raise_for_status()
            data = r.json()
            content = data["choices"][0]["message"]["content"]
            usage = data.get("usage", {})
            usage["latency_s"] = round(time.perf_counter() - t0, 2)
            usage["model"] = model
            return json.loads(content), usage
        except (httpx.HTTPError, json.JSONDecodeError, KeyError) as e:
            last_err = e
            time.sleep(1)
    raise LLMError(f"LLM call failed after {retries} tries: {last_err}")
