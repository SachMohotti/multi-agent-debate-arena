# Phase changelog

This document tracks what changed in each development phase of **Multi-Agent Domain Expert Debate Arena**.

| Phase | Status | Released | Summary |
| --- | --- | --- | --- |
| [Phase 0](#phase-0--project-setup) | Complete | 20-05-2026 | Repository setup and initial documentation |
| [Phase 1](#phase-1--mvp) | Complete | 25-05-2026 | Runnable Streamlit MVP with nine non-streaming API calls and incremental transcript UI |

---

## Phase 0 — Project setup

**Goal:** Establish the repository, describe the product, and capture the full product requirements.

**Status:** Complete

**Released:** 20-05-2026

**PRD / spec:** [PRDs/Phase-0_Initial-PRD.md](PRDs/Phase-0_Initial-PRD.md)

### Changes

- Created the GitHub repository and initial project layout.
- Added **README.md** with:
  - Project objective and high-level description
  - Tech stack (Python, Streamlit, OpenAI/Anthropic, session state)
  - Core features (topic input, personas, three-round debate, streaming, API config)
  - Expert persona table (Architect, Security, Product, Moderator)
  - Planned UI layout (sidebar, transcript, synthesis panel)
  - Getting started section (venv, `requirements.txt`, `streamlit run app.py`)
  - Project structure table
- Added **Documentation/PRDs/Phase-0_Initial-PRD.md** — product requirements (objective, stack, features, implementation notes, mock system prompts).
- Added **Documentation/PHASE-CHANGELOG.md** (this file) to track changes per phase.
- Created **Documentation/** folder and moved **PHASE-CHANGELOG.md** and **PRDs/** under it.

### Files

| Path | Action |
| --- | --- |
| `README.md` | Added |
| `Documentation/PRDs/Phase-0_Initial-PRD.md` | Added |
| `Documentation/PHASE-CHANGELOG.md` | Added |

### Notes

- Git: initial work landed in commit `Phase-0_Initial-Commit` (README + PRD).

---

## Phase 1 — MVP

**Goal:** Deliver a runnable local app where four experts debate a user topic across three rounds, with a moderator synthesis.

**Status:** Complete

**Released:** 25-05-2026

**PRD / spec:** [PRDs/Phase-1_MVP-PRD.md](PRDs/Phase-1_MVP-PRD.md)

**Bugfix PRD:** [PRDs/Phase-1_Fix-Transcript-Rendering-PRD.md](PRDs/Phase-1_Fix-Transcript-Rendering-PRD.md)

### Changes

- Added **Documentation/PRDs/Phase-1_MVP-PRD.md** — Phase 1 MVP requirements (four personas, debate flow, UI, implementation plan).
- Added **app.py** — Streamlit UI (sidebar config, topic input, color-coded transcript, synthesis panel).
- Added **personas.py** — Four Phase 1 experts plus moderator with authoritative system prompts.
- Added **debate.py** — Sequential Round 1–2 expert loop and Round 3 moderator; labeled transcripts for context.
- Added **llm_client.py** — OpenAI and Anthropic non-streaming chat.
- Added **requirements.txt** — dependencies with exact pins: `streamlit==1.57.0`, `openai==1.109.1`, `anthropic==0.104.1`.
- Added **tests/test_debate.py** — Unit tests for transcript formatting and prompt assembly.
- Added **.gitignore** — Python, virtual environments, secrets, Streamlit secrets, IDE/OS artifacts.
- Updated **README.md** — Phase 1 personas, working setup instructions, project structure.
- Created local **.venv/** and installed pinned dependencies from `requirements.txt`.
- Added **Documentation/PRDs/Phase-1_Fix-Transcript-Rendering-PRD.md** — spec to drop LLM streaming and use **9 simple non-streaming API calls** (8 experts + 1 moderator); one UI block per call.

### Transcript rendering fix (bugfix PRD)

**Verified:** Manually tested 25-05-2026.

- Removed LLM token streaming from `llm_client.py`, `debate.py`, and `app.py` (fixes duplicate transcript cards from per-token `st.markdown` updates).
- Each debate issues exactly **9** non-streaming API calls; the UI shows **8** expert transcript cards + **1** moderator synthesis panel.
- **Incremental UI:** One API call per `st.rerun()` via `advance_debate_step()` in `debate.py`; prior cards remain visible while the next call runs (per-call `st.spinner`).
- **Debate lifecycle:** Sidebar status moves to **Complete** after the synthesis panel is shown (final `st.rerun()` when `debate_step` reaches 9); **Start debate** and topic input re-enable.
- Updated **README.md** to remove streaming from user-facing docs (MVP PRD unchanged).

### Files

| Path | Action |
| --- | --- |
| `Documentation/PRDs/Phase-1_MVP-PRD.md` | Added |
| `Documentation/PRDs/Phase-1_Fix-Transcript-Rendering-PRD.md` | Added |
| `app.py` | Added; updated (step-based debate flow, incremental transcript, status on complete) |
| `personas.py` | Added |
| `debate.py` | Added; updated (`advance_debate_step`, `DEBATE_CALL_COUNT`, non-streaming only) |
| `llm_client.py` | Added; updated (non-streaming only) |
| `requirements.txt` | Added (pinned versions) |
| `tests/test_debate.py` | Added |
| `.gitignore` | Added |
| `README.md` | Updated |
| `Documentation/PHASE-CHANGELOG.md` | Updated |
