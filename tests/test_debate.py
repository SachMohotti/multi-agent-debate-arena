"""Unit tests for debate prompt and transcript helpers (no live API calls)."""

from debate import (
    DebateMessage,
    build_user_message,
    format_round_transcript,
    truncate_transcript_block,
)


def test_format_round_transcript_labels_speakers():
    messages = [
        DebateMessage(1, "architect", "The Pragmatic Architect", "Maintainability first."),
        DebateMessage(1, "engineer", "The Move-Fast Engineer", "Ship today."),
        DebateMessage(2, "architect", "The Pragmatic Architect", "Still disagree."),
    ]
    transcript = format_round_transcript(messages, 1)
    assert "The Pragmatic Architect:\nMaintainability first." in transcript
    assert "The Move-Fast Engineer:\nShip today." in transcript
    assert "Still disagree." not in transcript


def test_build_user_message_round_1():
    msg = build_user_message(1, "Should we use Kafka?")
    assert "Should we use Kafka?" in msg
    assert "Round 1" in msg
    assert "Round 1 transcript" not in msg


def test_build_user_message_round_2_includes_prior_round():
    msg = build_user_message(
        2,
        "Topic",
        round_1_transcript="Expert A:\nPoint one.",
    )
    assert "Round 1 transcript:" in msg
    assert "Expert A:\nPoint one." in msg
    assert "Round 2" in msg


def test_build_user_message_round_3_moderator():
    msg = build_user_message(
        3,
        "Topic",
        round_1_transcript="R1",
        round_2_transcript="R2",
    )
    assert "Round 1 transcript:\nR1" in msg
    assert "Round 2 transcript:\nR2" in msg
    assert "Synthesize" in msg


def test_truncate_transcript_block_short_text_unchanged():
    text = "Short response."
    assert truncate_transcript_block(text, max_chars=800) == text


def test_truncate_transcript_block_long_text_truncated_with_ellipsis():
    text = "a" * 1000
    truncated = truncate_transcript_block(text, max_chars=800)
    assert len(truncated) == 801
    assert truncated.endswith("…")
    assert truncated.startswith("a" * 800)


def test_format_round_transcript_truncates_long_blocks_but_keeps_labels():
    messages = [
        DebateMessage(1, "architect", "The Pragmatic Architect", "x" * 1000),
    ]
    transcript = format_round_transcript(messages, 1, max_chars=800)
    assert transcript.startswith("The Pragmatic Architect:\n")
    assert transcript.endswith("…")
    assert "x" * 1000 not in transcript
