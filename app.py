"""Streamlit entrypoint for the Multi-Agent Domain Expert Debate Arena."""

from __future__ import annotations

import html

import streamlit as st

from debate import (
    DEBATE_CALL_COUNT,
    CallUsage,
    advance_debate_step,
    message_from_dict,
    message_to_dict,
    step_persona_and_round,
)
from llm_client import TIER_CHOICES, LLMError, default_model, estimate_cost_usd, parse_tier_choice
from personas import PERSONA_BY_ID

EXAMPLE_TOPIC = (
    "Should we replace our batch ETL jobs with a real-time streaming pipeline "
    "before the Q3 product launch?"
)

STATUS_LABELS = {
    "idle": "Idle",
    "running": "Running…",
    "complete": "Complete",
    "error": "Error",
}


def init_session_state() -> None:
    defaults = {
        "messages": [],
        "synthesis": "",
        "debate_status": "idle",
        "error_message": "",
        "debate_step": 0,
        "debate_topic": "",
        "debate_provider": "OpenAI",
        "debate_api_key": "",
        "debate_model": "",
        "usage_log": [],
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def render_message_card(msg: dict) -> None:
    persona = PERSONA_BY_ID.get(msg["persona_id"])
    color = persona.color if persona else "#475569"
    name = msg["persona_name"]
    round_num = msg["round"]
    body = msg["content"]
    safe_name = html.escape(name)
    safe_body = html.escape(body)

    st.markdown(
        f"""
        <div style="
            border-left: 4px solid {color};
            padding: 0.75rem 1rem;
            margin-bottom: 1rem;
            background: rgba(0,0,0,0.03);
            border-radius: 0 8px 8px 0;
        ">
            <div style="font-weight: 600; color: {color}; margin-bottom: 0.25rem;">
                {safe_name} · Round {round_num}
            </div>
            <div style="white-space: pre-wrap;">{safe_body}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_transcript() -> None:
    for msg in st.session_state.messages:
        render_message_card(msg)


def _estimate_debate_cost(usage_log: list[dict]) -> float | None:
    """Sum per-call cost estimates; None if no call reported usage."""
    total = 0.0
    counted = False
    for entry in usage_log:
        cost = estimate_cost_usd(entry["model"], entry["input_tokens"], entry["output_tokens"])
        if cost is not None:
            total += cost
            counted = True
    return total if counted else None


def render_synthesis_panel(synthesis: str) -> None:
    st.subheader("Final synthesis")
    with st.container(border=True):
        st.markdown(synthesis)


def main() -> None:
    st.set_page_config(
        page_title="Multi-Agent Debate Arena",
        page_icon="⚔️",
        layout="wide",
    )
    init_session_state()

    st.title("Multi-Agent Domain Expert Debate Arena")
    st.caption(
        "Four engineering experts debate your hard decision; a moderator synthesizes the outcome."
    )

    running = st.session_state.debate_status == "running"

    with st.sidebar:
        st.header("Configuration")
        tier_choice = st.selectbox("Provider tier", list(TIER_CHOICES.keys()))
        provider, tier = parse_tier_choice(tier_choice)
        api_key = st.text_input("API key", type="password")
        model_default = default_model(provider, tier)
        model = st.text_input("Model", value=model_default)
        st.caption(
            "Economy tiers cost less per call and produce shorter, less nuanced answers; "
            "Expert tiers cost more but reason more thoroughly."
        )

        st.divider()
        status = st.session_state.debate_status
        st.metric("Debate status", STATUS_LABELS.get(status, status))

        if status == "complete" and st.session_state.usage_log:
            cost = _estimate_debate_cost(st.session_state.usage_log)
            if cost is not None:
                st.metric("Estimated cost", f"${cost:.4f}")
                st.caption("Rough estimate from token usage; check your provider dashboard for actual spend.")

        start = st.button(
            "Start debate",
            type="primary",
            disabled=running,
            use_container_width=True,
        )

        if st.session_state.error_message and status == "error":
            st.error(st.session_state.error_message)

    topic = st.text_area(
        "Decision topic",
        placeholder=EXAMPLE_TOPIC,
        height=120,
        disabled=running,
    )

    st.subheader("Debate transcript")
    transcript_area = st.container()
    synthesis_area = st.container()

    if start:
        if not topic.strip():
            st.error("Enter a decision topic before starting the debate.")
        elif not api_key.strip():
            st.sidebar.error("API key is required. Enter your key in the sidebar.")
        else:
            st.session_state.messages = []
            st.session_state.synthesis = ""
            st.session_state.error_message = ""
            st.session_state.debate_step = 0
            st.session_state.debate_status = "running"
            st.session_state.debate_topic = topic.strip()
            st.session_state.debate_provider = provider
            st.session_state.debate_api_key = api_key.strip()
            st.session_state.debate_model = model.strip()
            st.session_state.usage_log = []
            st.rerun()

    with transcript_area:
        if st.session_state.messages:
            render_transcript()
        elif st.session_state.debate_status not in ("complete", "error", "running"):
            st.info("Start a debate to see the expert transcript here.")

    if st.session_state.debate_status == "running":
        step = st.session_state.debate_step
        if step < DEBATE_CALL_COUNT:
            persona, round_num = step_persona_and_round(step)

            def spinner_factory(p, r):
                return st.spinner(f"{p.name} — Round {r}…")

            def on_usage(usage: CallUsage) -> None:
                st.session_state.usage_log.append(
                    {
                        "persona_id": usage.persona_id,
                        "model": usage.model,
                        "input_tokens": usage.input_tokens,
                        "output_tokens": usage.output_tokens,
                    }
                )

            try:
                messages = [message_from_dict(d) for d in st.session_state.messages]
                messages, synthesis, next_step = advance_debate_step(
                    st.session_state.debate_topic,
                    st.session_state.debate_provider,
                    st.session_state.debate_api_key,
                    st.session_state.debate_model,
                    messages,
                    step,
                    spinner_factory=spinner_factory,
                    on_usage=on_usage,
                )
                if step < 8:
                    st.session_state.messages.append(message_to_dict(messages[-1]))
                else:
                    st.session_state.synthesis = synthesis
                st.session_state.debate_step = next_step
                if next_step < DEBATE_CALL_COUNT:
                    st.rerun()
                else:
                    st.session_state.debate_status = "complete"
                    st.rerun()
            except LLMError as exc:
                st.session_state.debate_status = "error"
                st.session_state.error_message = exc.user_message
                st.sidebar.error(exc.user_message)

    if st.session_state.synthesis and st.session_state.debate_status == "complete":
        with synthesis_area:
            render_synthesis_panel(st.session_state.synthesis)


if __name__ == "__main__":
    main()
