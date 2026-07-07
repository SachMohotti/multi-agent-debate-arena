"""Thin LLM client abstraction for OpenAI and Anthropic."""

from __future__ import annotations

import sys
from dataclasses import dataclass
from typing import Literal

Provider = Literal["OpenAI", "Anthropic"]
Tier = Literal["Expert", "Economy"]

TIERED_MODELS: dict[Provider, dict[Tier, str]] = {
    "OpenAI": {"Expert": "gpt-5.4", "Economy": "gpt-5.4-mini"},
    "Anthropic": {"Expert": "claude-sonnet-4-6", "Economy": "claude-haiku-4-5"},
}

# Ordered (label -> provider/tier) map driving the sidebar tier selector.
TIER_CHOICES: dict[str, tuple[Provider, Tier]] = {
    "OpenAI (Expert)": ("OpenAI", "Expert"),
    "OpenAI (Economy)": ("OpenAI", "Economy"),
    "Anthropic (Expert)": ("Anthropic", "Expert"),
    "Anthropic (Economy)": ("Anthropic", "Economy"),
}

# Rough $ per 1M tokens (input, output). Illustrative only, for the in-app estimate.
_COST_PER_MILLION_TOKENS: dict[str, tuple[float, float]] = {
    "gpt-5.4": (5.00, 15.00),
    "gpt-5.4-mini": (0.25, 1.00),
    "claude-sonnet-4-6": (3.00, 15.00),
    "claude-haiku-4-5": (0.25, 1.25),
}
_FALLBACK_COST_PER_MILLION_TOKENS = (1.00, 3.00)

DEFAULT_EXPERT_MAX_TOKENS = 512
DEFAULT_MODERATOR_MAX_TOKENS = 768


@dataclass
class ChatResult:
    content: str
    input_tokens: int | None
    output_tokens: int | None


class LLMError(Exception):
    """Base error for LLM calls with a user-facing message."""

    def __init__(self, message: str, *, retryable: bool = False) -> None:
        super().__init__(message)
        self.user_message = message
        self.retryable = retryable


def default_model(provider: Provider, tier: Tier = "Expert") -> str:
    return TIERED_MODELS[provider][tier]


def parse_tier_choice(label: str) -> tuple[Provider, Tier]:
    return TIER_CHOICES[label]


def estimate_cost_usd(model: str, input_tokens: int | None, output_tokens: int | None) -> float | None:
    """Rough cost estimate from token usage. Returns None if usage is unknown."""
    if input_tokens is None or output_tokens is None:
        return None
    input_rate, output_rate = _COST_PER_MILLION_TOKENS.get(model, _FALLBACK_COST_PER_MILLION_TOKENS)
    return (input_tokens * input_rate + output_tokens * output_rate) / 1_000_000


def chat(
    provider: Provider,
    api_key: str,
    model: str,
    system: str,
    user: str,
    *,
    max_tokens: int = DEFAULT_EXPERT_MAX_TOKENS,
) -> ChatResult:
    """Single non-streaming completion. Raises LLMError on failure."""
    if not api_key.strip():
        raise LLMError("API key is required. Enter your key in the sidebar.")

    if provider == "OpenAI":
        result = _chat_openai(api_key, model, system, user, max_tokens)
    else:
        result = _chat_anthropic(api_key, model, system, user, max_tokens)

    print(
        f"[llm_client] provider={provider} model={model} "
        f"input_tokens={result.input_tokens} output_tokens={result.output_tokens}",
        file=sys.stderr,
    )
    return result


def _chat_openai(api_key: str, model: str, system: str, user: str, max_tokens: int) -> ChatResult:
    try:
        from openai import APIConnectionError, APIStatusError, AuthenticationError, OpenAI, RateLimitError
    except ImportError as exc:
        raise LLMError("OpenAI package is not installed. Run: pip install openai") from exc

    client = OpenAI(api_key=api_key)
    try:
        response = client.chat.completions.create(
            model=model,
            max_completion_tokens=max_tokens,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        )
        content = response.choices[0].message.content
        if not content:
            raise LLMError("OpenAI returned an empty response. Try again.")
        usage = response.usage
        return ChatResult(
            content=content,
            input_tokens=usage.prompt_tokens if usage else None,
            output_tokens=usage.completion_tokens if usage else None,
        )
    except AuthenticationError as exc:
        raise LLMError("OpenAI authentication failed. Check your API key.") from exc
    except RateLimitError as exc:
        raise LLMError("OpenAI rate limit reached. Wait a moment and try again.", retryable=True) from exc
    except APIConnectionError as exc:
        raise LLMError("Could not reach OpenAI. Check your network and try again.", retryable=True) from exc
    except APIStatusError as exc:
        if exc.status_code in (401, 403):
            raise LLMError("OpenAI authentication failed. Check your API key.") from exc
        raise _status_error("OpenAI", exc.status_code, str(exc)) from exc


def _chat_anthropic(api_key: str, model: str, system: str, user: str, max_tokens: int) -> ChatResult:
    try:
        import anthropic
        from anthropic import APIConnectionError, APIStatusError, AuthenticationError, RateLimitError
    except ImportError as exc:
        raise LLMError("Anthropic package is not installed. Run: pip install anthropic") from exc

    client = anthropic.Anthropic(api_key=api_key)
    try:
        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            system=system,
            messages=[{"role": "user", "content": user}],
        )
        parts = [block.text for block in response.content if block.type == "text"]
        content = "".join(parts).strip()
        if not content:
            raise LLMError("Anthropic returned an empty response. Try again.")
        usage = response.usage
        return ChatResult(
            content=content,
            input_tokens=usage.input_tokens if usage else None,
            output_tokens=usage.output_tokens if usage else None,
        )
    except AuthenticationError as exc:
        raise LLMError("Anthropic authentication failed. Check your API key.") from exc
    except RateLimitError as exc:
        raise LLMError("Anthropic rate limit reached. Wait a moment and try again.", retryable=True) from exc
    except APIConnectionError as exc:
        raise LLMError("Could not reach Anthropic. Check your network and try again.", retryable=True) from exc
    except APIStatusError as exc:
        if exc.status_code in (401, 403):
            raise LLMError("Anthropic authentication failed. Check your API key.") from exc
        raise _status_error("Anthropic", exc.status_code, str(exc)) from exc


def _status_error(provider: str, status_code: int, detail: str) -> LLMError:
    if status_code == 429:
        return LLMError(f"{provider} rate limit reached. Wait a moment and try again.", retryable=True)
    if status_code >= 500:
        return LLMError(f"{provider} service error ({status_code}). Try again later.", retryable=True)
    return LLMError(f"{provider} request failed ({status_code}): {detail}")
