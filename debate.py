"""Debate orchestration: rounds, prompts, and sequential LLM calls."""

from __future__ import annotations

from collections.abc import Callable
from contextlib import AbstractContextManager, nullcontext
from dataclasses import dataclass
from typing import Any

from llm_client import (
    DEFAULT_EXPERT_MAX_TOKENS,
    DEFAULT_MODERATOR_MAX_TOKENS,
    LLMError,
    Provider,
    chat,
)
from personas import EXPERTS, MODERATOR, Persona


@dataclass
class DebateMessage:
    round: int
    persona_id: str
    persona_name: str
    content: str


@dataclass
class CallUsage:
    persona_id: str
    model: str
    input_tokens: int | None
    output_tokens: int | None


OnMessageStart = Callable[[Persona, int], None]
OnMessageComplete = Callable[[DebateMessage], None]
OnSynthesisComplete = Callable[[str], None]
OnUsage = Callable[[CallUsage], None]
SpinnerFactory = Callable[[Persona, int], AbstractContextManager[None]]

DEBATE_CALL_COUNT = 9
TRANSCRIPT_BLOCK_MAX_CHARS = 800


def step_persona_and_round(step: int) -> tuple[Persona, int]:
    """Map debate step index (0–8) to speaker and round."""
    if step < 8:
        return EXPERTS[step % 4], step // 4 + 1
    return MODERATOR, 3


def advance_debate_step(
    topic: str,
    provider: Provider,
    api_key: str,
    model: str,
    messages: list[DebateMessage],
    step: int,
    *,
    spinner_factory: SpinnerFactory | None = None,
    on_usage: OnUsage | None = None,
) -> tuple[list[DebateMessage], str, int]:
    """
    Run a single LLM call at `step` (0–8).

    Returns (messages, synthesis, next_step). next_step is 9 when finished;
    synthesis is non-empty only after the moderator call (step 8).
    """
    persona, round_num = step_persona_and_round(step)

    if step < 8:
        round_1 = format_round_transcript(messages, 1) if round_num == 2 else ""
        user_message = build_user_message(
            round_num,
            topic,
            round_1_transcript=round_1,
        )
        content = _complete(
            provider,
            api_key,
            model,
            persona,
            user_message,
            round_num,
            spinner_factory=spinner_factory,
            on_usage=on_usage,
        )
        messages.append(
            DebateMessage(
                round=round_num,
                persona_id=persona.id,
                persona_name=persona.name,
                content=content,
            )
        )
        return messages, "", step + 1

    round_1_transcript = format_round_transcript(messages, 1)
    round_2_transcript = format_round_transcript(messages, 2)
    moderator_user = build_user_message(
        3,
        topic,
        round_1_transcript=round_1_transcript,
        round_2_transcript=round_2_transcript,
    )
    synthesis = _complete(
        provider,
        api_key,
        model,
        MODERATOR,
        moderator_user,
        3,
        spinner_factory=spinner_factory,
        on_usage=on_usage,
    )
    return messages, synthesis, DEBATE_CALL_COUNT


def truncate_transcript_block(text: str, max_chars: int = TRANSCRIPT_BLOCK_MAX_CHARS) -> str:
    """Truncate a single speaker's content to max_chars, appending an ellipsis if cut."""
    if len(text) <= max_chars:
        return text
    return text[:max_chars].rstrip() + "…"


def format_round_transcript(
    messages: list[DebateMessage],
    round_num: int,
    max_chars: int = TRANSCRIPT_BLOCK_MAX_CHARS,
) -> str:
    """Format messages for a single round as labeled, length-capped speaker blocks."""
    blocks: list[str] = []
    for msg in messages:
        if msg.round == round_num:
            content = truncate_transcript_block(msg.content, max_chars)
            blocks.append(f"{msg.persona_name}:\n{content}")
    return "\n\n".join(blocks)


def build_user_message(
    round_num: int,
    topic: str,
    *,
    round_1_transcript: str = "",
    round_2_transcript: str = "",
) -> str:
    if round_num == 1:
        return (
            f"Decision topic:\n{topic}\n\n"
            "This is Round 1 (initial take). Provide your position on this decision."
        )
    if round_num == 2:
        return (
            f"Decision topic:\n{topic}\n\n"
            f"Round 1 transcript:\n{round_1_transcript}\n\n"
            "This is Round 2 (critique and response). Respond to the other experts' Round 1 positions."
        )
    return (
        f"Decision topic:\n{topic}\n\n"
        f"Round 1 transcript:\n{round_1_transcript}\n\n"
        f"Round 2 transcript:\n{round_2_transcript}\n\n"
        "Synthesize the debate and recommend a path forward."
    )


def _complete(
    provider: Provider,
    api_key: str,
    model: str,
    persona: Persona,
    user_message: str,
    round_num: int,
    *,
    spinner_factory: SpinnerFactory | None = None,
    on_usage: OnUsage | None = None,
) -> str:
    """One non-streaming LLM call; optional spinner wraps the request."""
    max_tokens = DEFAULT_MODERATOR_MAX_TOKENS if persona is MODERATOR else DEFAULT_EXPERT_MAX_TOKENS

    def _invoke() -> str:
        try:
            result = chat(
                provider,
                api_key,
                model,
                persona.system_prompt,
                user_message,
                max_tokens=max_tokens,
            )
            if not result.content.strip():
                raise LLMError(f"{persona.name} returned an empty response. Try again.")
            if on_usage:
                on_usage(
                    CallUsage(
                        persona_id=persona.id,
                        model=model,
                        input_tokens=result.input_tokens,
                        output_tokens=result.output_tokens,
                    )
                )
            return result.content.strip()
        except LLMError:
            raise
        except Exception as exc:
            raise LLMError(
                f"Failed while generating a response for {persona.name}: {exc}"
            ) from exc

    ctx = spinner_factory(persona, round_num) if spinner_factory else nullcontext()
    with ctx:
        return _invoke()


def run_debate(
    topic: str,
    provider: Provider,
    api_key: str,
    model: str,
    *,
    on_message_start: OnMessageStart | None = None,
    on_message_complete: OnMessageComplete | None = None,
    on_synthesis_complete: OnSynthesisComplete | None = None,
    spinner_factory: SpinnerFactory | None = None,
    on_usage: OnUsage | None = None,
) -> tuple[list[DebateMessage], str]:
    """
    Run a full three-round debate. Returns (expert messages, synthesis).

    Issues exactly nine non-streaming LLM calls (8 experts + 1 moderator).
    Expert messages are in `messages`; moderator output is returned separately as synthesis.
    """
    messages: list[DebateMessage] = []
    synthesis = ""

    for step in range(DEBATE_CALL_COUNT):
        persona, round_num = step_persona_and_round(step)
        if on_message_start:
            on_message_start(persona, round_num)

        messages, synthesis, next_step = advance_debate_step(
            topic,
            provider,
            api_key,
            model,
            messages,
            step,
            spinner_factory=spinner_factory,
            on_usage=on_usage,
        )

        if step < 8:
            if on_message_complete:
                on_message_complete(messages[-1])
        elif on_synthesis_complete:
            on_synthesis_complete(synthesis)

    return messages, synthesis


def message_to_dict(msg: DebateMessage) -> dict[str, Any]:
    return {
        "round": msg.round,
        "persona_id": msg.persona_id,
        "persona_name": msg.persona_name,
        "content": msg.content,
    }


def message_from_dict(data: dict[str, Any]) -> DebateMessage:
    return DebateMessage(
        round=int(data["round"]),
        persona_id=str(data["persona_id"]),
        persona_name=str(data["persona_name"]),
        content=str(data["content"]),
    )
