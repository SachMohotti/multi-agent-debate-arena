"""Thin LLM client abstraction for OpenAI and Anthropic."""

from __future__ import annotations

from typing import Literal

Provider = Literal["OpenAI", "Anthropic"]

DEFAULT_MODELS: dict[Provider, str] = {
    "OpenAI": "gpt-4o",
    "Anthropic": "claude-3-5-sonnet-20241022",
}


class LLMError(Exception):
    """Base error for LLM calls with a user-facing message."""

    def __init__(self, message: str, *, retryable: bool = False) -> None:
        super().__init__(message)
        self.user_message = message
        self.retryable = retryable


def default_model(provider: Provider) -> str:
    return DEFAULT_MODELS[provider]


def chat(
    provider: Provider,
    api_key: str,
    model: str,
    system: str,
    user: str,
) -> str:
    """Single non-streaming completion. Raises LLMError on failure."""
    if not api_key.strip():
        raise LLMError("API key is required. Enter your key in the sidebar.")

    if provider == "OpenAI":
        return _chat_openai(api_key, model, system, user)
    return _chat_anthropic(api_key, model, system, user)


def _chat_openai(api_key: str, model: str, system: str, user: str) -> str:
    try:
        from openai import APIConnectionError, APIStatusError, AuthenticationError, OpenAI, RateLimitError
    except ImportError as exc:
        raise LLMError("OpenAI package is not installed. Run: pip install openai") from exc

    client = OpenAI(api_key=api_key)
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        )
        content = response.choices[0].message.content
        if not content:
            raise LLMError("OpenAI returned an empty response. Try again.")
        return content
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


def _chat_anthropic(api_key: str, model: str, system: str, user: str) -> str:
    try:
        import anthropic
        from anthropic import APIConnectionError, APIStatusError, AuthenticationError, RateLimitError
    except ImportError as exc:
        raise LLMError("Anthropic package is not installed. Run: pip install anthropic") from exc

    client = anthropic.Anthropic(api_key=api_key)
    try:
        response = client.messages.create(
            model=model,
            max_tokens=2048,
            system=system,
            messages=[{"role": "user", "content": user}],
        )
        parts = [block.text for block in response.content if block.type == "text"]
        content = "".join(parts).strip()
        if not content:
            raise LLMError("Anthropic returned an empty response. Try again.")
        return content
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
