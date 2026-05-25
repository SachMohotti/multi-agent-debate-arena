"""Unit tests for debate prompt and transcript helpers (no live API calls)."""

from debate import DebateMessage, build_user_message, format_round_transcript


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
