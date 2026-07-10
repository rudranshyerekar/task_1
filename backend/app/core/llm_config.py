"""
LLM Configuration — Central Groq client with automatic model failover.

Every LangGraph node and tool in the app calls `get_completion()` from this
module. Nothing calls `client.chat.completions.create()` directly — this is
the single point of control so that if Groq deprecates the active model,
we change one env var and everything keeps working.

See PRD §2.1 for the design rationale.
"""

import logging
from groq import Groq
from app.core.config import settings

logger = logging.getLogger(__name__)

# ── Model names from config ─────────────────────────────────────────────────
GROQ_MODEL_NAME: str = settings.GROQ_MODEL_NAME
GROQ_FALLBACK_MODEL: str = settings.GROQ_FALLBACK_MODEL

# ── Groq client (single instance, reused across the app) ────────────────────
client = Groq(api_key=settings.GROQ_API_KEY)


def get_completion(
    messages: list[dict],
    tools: list[dict] | None = None,
    json_mode: bool = False,
    model: str | None = None,
    temperature: float = 0.1,
    max_tokens: int = 4096,
):
    """
    Central call point for every LLM invocation in the app.

    If the configured model errors with a model_decommissioned code,
    automatically retries once against the documented fallback model
    and logs a warning so it's visible in demo/logs.

    Args:
        messages: OpenAI-format message list.
        tools: Tool definitions for function calling (optional).
        json_mode: If True, request structured JSON output.
        model: Override the default model (rare — use for testing).
        temperature: Sampling temperature (default 0.1 for deterministic output).
        max_tokens: Maximum output tokens.

    Returns:
        Groq ChatCompletion response object.
    """
    active_model = model or GROQ_MODEL_NAME

    kwargs = {
        "model": active_model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }

    if tools:
        kwargs["tools"] = tools
        kwargs["tool_choice"] = "auto"

    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}

    try:
        response = client.chat.completions.create(**kwargs)
        return response

    except Exception as e:
        error_str = str(e).lower()

        # Handle model deprecation — automatic failover
        if "decommissioned" in error_str or "model_decommissioned" in error_str:
            logger.warning(
                f"[LLM FAILOVER] {active_model} unavailable, "
                f"falling back to {GROQ_FALLBACK_MODEL}"
            )
            kwargs["model"] = GROQ_FALLBACK_MODEL
            return client.chat.completions.create(**kwargs)

        # Re-raise any other error
        logger.error(f"[LLM ERROR] {active_model}: {e}")
        raise


def test_connection() -> dict:
    """
    Quick health check — confirms the active model is responding.
    Call this at startup or before building anything on top of the LLM.

    Returns:
        dict with model name and a snippet of the response.
    """
    try:
        response = get_completion(
            messages=[{"role": "user", "content": "Respond with: OK"}],
            max_tokens=10,
        )
        return {
            "status": "ok",
            "model": response.model,
            "response": response.choices[0].message.content,
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
        }
