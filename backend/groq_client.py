"""Minimal Groq adapter used by the backend.

This module provides a `client` object with the same small surface
used by the project (`client.chat.completions.create(...)`) so the rest
of the code can remain mostly unchanged.

Usage:
- Add `GROQ_API_KEY` to your `.env` (or environment).
- Optionally set `GROQ_API_URL` to the full Groq model endpoint you want
  to use (for example a model route for `llama-3-70b`). If not provided,
  a conservative default is used but you should set the real endpoint.

This adapter uses `requests` and `python-dotenv` (both already in
`requirements.txt`). It attempts to be lenient about the exact JSON
shape returned by different Groq endpoints.
"""
from __future__ import annotations

import json
import os
from types import SimpleNamespace
from typing import Any, Dict, List, Optional

import requests
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
# Allow the user to configure the exact endpoint. Supply a working
# Groq model endpoint here (e.g. one that serves Llama-3-70B).
GROQ_API_URL = os.getenv(
    "GROQ_API_URL",
    os.getenv("GROQ_BASE_URL", "https://api.groq.com/v1/models/llama-3-70b/outputs"),
)


def _ensure_key() -> None:
    if not GROQ_API_KEY:
        raise RuntimeError(
            "GROQ_API_KEY not set. Add it to .env or the environment."
        )


# def _format_messages(messages: Optional[List[Dict[str, str]]]) -> str:
#     if not messages:
#         return ""
#     parts: List[str] = []
#     for m in messages:
#         role = m.get("role") if isinstance(m, dict) else None
#         content = m.get("content") if isinstance(m, dict) else str(m)
#         parts.append(f"{role}: {content}")
#     return "\n\n".join(parts)


def _extract_text_from_response(data: Any) -> str:
    # Try a few common envelope shapes from different LLM APIs.
    if isinstance(data, dict):
        # OpenAI-like
        if "choices" in data:
            try:
                msg = data["choices"][0]["message"]
                if isinstance(msg, dict):
                    c = msg.get("content")
                    if isinstance(c, str):
                        return c
                    if isinstance(c, dict):
                        return c.get("text") or json.dumps(c)
            except Exception:
                pass

        # Groq-style / other shaped responses
        if "output" in data:
            out = data["output"]
            texts: List[str] = []

            def _traverse(o: Any) -> Optional[str]:
                if isinstance(o, str):
                    return o
                if isinstance(o, dict):
                    if "text" in o and isinstance(o["text"], str):
                        return o["text"]
                    for v in o.values():
                        t = _traverse(v)
                        if t:
                            return t
                if isinstance(o, list):
                    for e in o:
                        t = _traverse(e)
                        if t:
                            return t
                return None

            if isinstance(out, list):
                for item in out:
                    t = _traverse(item)
                    if t:
                        texts.append(t)
                if texts:
                    return "\n".join(texts)

        # Simple keys
        for key in ("text", "content", "completion"):
            if key in data and isinstance(data[key], str):
                return data[key]

    # Fallback: stringify the whole payload
    try:
        return json.dumps(data)
    except Exception:
        return str(data)


def _post_request(payload: Dict[str, Any]) -> SimpleNamespace:
    _ensure_key()
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
    url = GROQ_API_URL
    r = requests.post(url, headers=headers, json=payload, timeout=120)
    try:
        data = r.json()
    except Exception:
        content = r.text
    else:
        content = _extract_text_from_response(data)

    return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content))])


class _ChatCompletions:
    def __init__(self) -> None:
        pass

    def create(
        self,
        model: Optional[str] = None,
        messages: Optional[List[Dict[str, str]]] = None,
        temperature: float = 0.2,
        response_format: Optional[Dict[str, str]] = None,
    ) -> SimpleNamespace:
        payload: Dict[str, Any] = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
        }
        if response_format is not None:
            payload["response_format"] = response_format

        # Also include a convenience `input` field with flattened messages
        # payload["input"] = _format_messages(messages) if messages else None
        return _post_request(payload)


class GroqClient:
    def __init__(self) -> None:
        self.chat = SimpleNamespace(completions=_ChatCompletions())


# Module-level `client` object kept for compatibility with the project's
# existing calls like `client.chat.completions.create(...)`.
client = GroqClient()
