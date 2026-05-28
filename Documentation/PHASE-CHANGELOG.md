# Phase changelog

This document tracks what changed in each development phase of **Multi-Agent Domain Expert Debate Arena**.

| Phase | Status | Released | Summary |
| --- | --- | --- | --- |
| [Phase 0](#phase-0--project-setup) | Complete | 20-05-2026 | Repository setup and initial documentation |
| [Phase 1](#phase-1--mvp) | Complete | 25-05-2026 | Runnable Streamlit MVP ([1a](#phase-1a--mvp) + [1b](#phase-1b--transcript-rendering-fix)) |
| [Phase 2a](#phase-2a--api-cost-optimisation-planned) | Planned | — | Lower cost per run on fixed 9-call debate |
| [Phase 2b](#phase-2b--transcript-formatting-planned) | Planned | — | Markdown rendering and whitespace normalisation |
| [Phase 3a](#phase-3a--synthesis-export-planned) | Planned | — | Download synthesis as `.md` |
| [Phase 3b](#phase-3b--configurable-agents-planned) | Planned | — | User selects which built-in experts debate |
| [Phase 3c](#phase-3c--custom-agents-planned) | Planned | — | Add custom expert personas in-session |
| [Phase 4a](#phase-4a--continue-conversation-planned) | Planned | — | Post-debate moderator follow-up chat |

**PRD index:** [PRDs/](PRDs/) — filenames use letter suffixes (`Phase-1a_…`, `Phase-2a_…`, etc.) for implementation order within a phase number.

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

**PRD / spec (1a):** [PRDs/Phase-1a_MVP-PRD.md](PRDs/Phase-1a_MVP-PRD.md)

**PRD / spec (1b):** [PRDs/Phase-1b_Fix-Transcript-Rendering-PRD.md](PRDs/Phase-1b_Fix-Transcript-Rendering-PRD.md)

### Phase 1a — MVP

- Added **Documentation/PRDs/Phase-1a_MVP-PRD.md** (originally `Phase-1_MVP-PRD.md`) — MVP requirements (four personas, debate flow, UI, implementation plan).
- Added **app.py** — Streamlit UI (sidebar config, topic input, color-coded transcript, synthesis panel).
- Added **personas.py** — Four experts plus moderator with authoritative system prompts.
- Added **debate.py** — Sequential Round 1–2 expert loop and Round 3 moderator; labeled transcripts for context.
- Added **llm_client.py** — OpenAI and Anthropic non-streaming chat.
- Added **requirements.txt** — dependencies with exact pins: `streamlit==1.57.0`, `openai==1.109.1`, `anthropic==0.104.1`.
- Added **tests/test_debate.py** — Unit tests for transcript formatting and prompt assembly.
- Added **.gitignore** — Python, virtual environments, secrets, Streamlit secrets, IDE/OS artifacts.
- Updated **README.md** — Phase 1 personas, working setup instructions, project structure.
- Created local **.venv/** and installed pinned dependencies from `requirements.txt`.

### Phase 1b — Transcript rendering fix

**Verified:** Manually tested 25-05-2026.

- Added **Documentation/PRDs/Phase-1b_Fix-Transcript-Rendering-PRD.md** (originally `Phase-1_Fix-Transcript-Rendering-PRD.md`) — nine non-streaming API calls; one UI block per call.
- Removed LLM token streaming from `llm_client.py`, `debate.py`, and `app.py` (fixes duplicate transcript cards from per-token `st.markdown` updates).
- Each debate issues exactly **9** non-streaming API calls; the UI shows **8** expert transcript cards + **1** moderator synthesis panel.
- **Incremental UI:** One API call per `st.rerun()` via `advance_debate_step()` in `debate.py`; prior cards remain visible while the next call runs (per-call `st.spinner`).
- **Debate lifecycle:** Sidebar status moves to **Complete** after the synthesis panel is shown (final `st.rerun()` when `debate_step` reaches 9); **Start debate** and topic input re-enable.
- Updated **README.md** to remove streaming from user-facing docs (Phase 1a MVP PRD unchanged as historical spec).

### Files

| Path | Action |
| --- | --- |
| `Documentation/PRDs/Phase-1a_MVP-PRD.md` | Added (renamed from `Phase-1_MVP-PRD.md`) |
| `Documentation/PRDs/Phase-1b_Fix-Transcript-Rendering-PRD.md` | Added (renamed from `Phase-1_Fix-Transcript-Rendering-PRD.md`) |
| `app.py` | Added; updated (step-based debate flow, incremental transcript, status on complete) |
| `personas.py` | Added |
| `debate.py` | Added; updated (`advance_debate_step`, `DEBATE_CALL_COUNT`, non-streaming only) |
| `llm_client.py` | Added; updated (non-streaming only) |
| `requirements.txt` | Added (pinned versions) |
| `tests/test_debate.py` | Added |
| `.gitignore` | Added |
| `README.md` | Updated |
| `Documentation/PHASE-CHANGELOG.md` | Updated |

### Documentation (25-05-2026)

- Renamed Phase 1 PRDs to **1a** / **1b** naming convention.
- Added planned PRDs for Phases **2a**, **2b**, **3a**, **3b**, **3c**, and **4a**.

---

## Phase 2a — API cost optimisation (planned)

**Goal:** Reduce average cost per full debate without changing the four-expert, three-round structure.

**Status:** Planned

**PRD / spec:** [PRDs/Phase-2a_Cost-Optimisation-PRD.md](PRDs/Phase-2a_Cost-Optimisation-PRD.md)

---

## Phase 2b — Transcript formatting (planned)

**Goal:** Normalise whitespace and render transcript/synthesis as readable markdown.

**Status:** Planned

**PRD / spec:** [PRDs/Phase-2b_Transcript-Formatting-PRD.md](PRDs/Phase-2b_Transcript-Formatting-PRD.md)

---

## Phase 3a — Synthesis export (planned)

**Goal:** Download moderator synthesis as a `.md` file after debate completes.

**Status:** Planned

**PRD / spec:** [PRDs/Phase-3a_Synthesis-Export-PRD.md](PRDs/Phase-3a_Synthesis-Export-PRD.md)

---

## Phase 3b — Configurable agents (planned)

**Goal:** User selects which built-in experts participate; dynamic API call count.

**Status:** Planned

**PRD / spec:** [PRDs/Phase-3b_Configurable-Agents-PRD.md](PRDs/Phase-3b_Configurable-Agents-PRD.md)

---

## Phase 3c — Custom agents (planned)

**Goal:** Add, edit, and remove custom expert personas in-session; include in roster.

**Status:** Planned

**PRD / spec:** [PRDs/Phase-3c_Custom-Agents-PRD.md](PRDs/Phase-3c_Custom-Agents-PRD.md)

---

## Phase 4a — Continue conversation (planned)

**Goal:** Post-debate follow-up Q&A with the Moderator using debate context.

**Status:** Planned

**PRD / spec:** [PRDs/Phase-4a_Continue-Conversation-PRD.md](PRDs/Phase-4a_Continue-Conversation-PRD.md)
