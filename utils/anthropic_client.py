from __future__ import annotations

import os
from typing import Any


DEFAULT_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-6")


def anthropic_is_configured() -> bool:
    return bool(os.getenv("ANTHROPIC_API_KEY"))


def _extract_text(message: Any) -> str:
    chunks: list[str] = []
    for block in getattr(message, "content", []):
        text = getattr(block, "text", None)
        if text:
            chunks.append(text)
    return "\n".join(chunks).strip()


def call_anthropic(
    *,
    system_prompt: str,
    user_prompt: str,
    max_tokens: int = 1200,
    temperature: float = 0.2,
) -> tuple[str | None, str | None]:
    """Call Anthropic Messages API and return (text, error)."""
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return None, "Set ANTHROPIC_API_KEY in the environment to enable AI generation."

    try:
        from anthropic import Anthropic
    except ImportError:
        return None, "Install the anthropic package from requirements.txt to enable AI generation."

    try:
        client = Anthropic(api_key=api_key)
        message = client.messages.create(
            model=DEFAULT_MODEL,
            max_tokens=max_tokens,
            temperature=temperature,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
        )
    except Exception as exc:  # The UI should show provider/configuration failures cleanly.
        return None, f"Anthropic request failed: {exc}"

    text = _extract_text(message)
    if not text:
        return None, "Anthropic returned an empty response."
    return text, None
