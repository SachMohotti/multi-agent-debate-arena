"""Debate orchestration: rounds, prompts, and sequential LLM calls."""

from __future__ import annotations

from collections.abc import Callable
from contextlib import AbstractContextManager, nullcontext
from dataclasses import dataclass
from typing import Any

from llm_client import LLMError, Provider, chat
from personas import EXPERTS, MODERATOR, Persona


@dataclass
class DebateMessage:
    round: int
    persona_id: str
    persona_name: str
    content: str


OnMessageStart = Callable[[Persona, int], None]
OnMessageComplete = Callable[[DebateMessage], None]
OnSynthesisComplete = Callable[[str], None]
SpinnerFactory = Callable[[Persona, int], AbstractContextManager[None]]

DEBATE_CALL_COUNT = 9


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
    )
    return messages, synthesis, DEBATE_CALL_COUNT


def format_round_transcript(messages: list[DebateMessage], round_num: int) -> str:
    """Format messages for a single round as labeled speaker blocks."""
    blocks: list[str] = []
    for msg in messages:
        if msg.round == round_num:
            blocks.append(f"{msg.persona_name}:\n{msg.content}")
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
) -> str:
    """One non-streaming LLM call; optional spinner wraps the request."""

    def _invoke() -> str:
        try:
            content = chat(
                provider,
                api_key,
                model,
                persona.system_prompt,
                user_message,
            )
            if not content.strip():
                raise LLMError(f"{persona.name} returned an empty response. Try again.")
            return content.strip()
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
