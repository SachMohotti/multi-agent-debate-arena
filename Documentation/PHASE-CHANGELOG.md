# Phase changelog

This document tracks what changed in each development phase of **Multi-Agent Domain Expert Debate Arena**.

| Phase | Status | Released | Summary |
| --- | --- | --- | --- |
| [Phase 0](#phase-0--project-setup) | Complete | 20-05-2026 | Repository setup and initial documentation |
| [Phase 1](#phase-1--mvp) | Complete | 25-05-2026 | Runnable Streamlit MVP ([1a](#phase-1a--mvp) + [1b](#phase-1b--transcript-rendering-fix)) |
| [Phase 2a](#phase-2a--api-cost-optimisation) | Complete | 07-07-2026 | Lower cost per run on fixed 9-call debate |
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

## Phase 2a — API cost optimisation

**Goal:** Reduce average cost per full debate without changing the four-expert, three-round structure.

**Status:** Complete (implementation); live-provider cost benchmarking not run in this environment (no API keys available) — verify against a provider dashboard before relying on the ≤6¢ target.

**Released:** 07-07-2026

**PRD / spec:** [PRDs/Phase-2a_Cost-Optimisation-PRD.md](PRDs/Phase-2a_Cost-Optimisation-PRD.md)

### Changes

- **`llm_client.py`** — Added `max_tokens` param to `chat()` (default 512), tiered default models per provider (`TIERED_MODELS`: OpenAI Expert/Economy = `gpt-5.4`/`gpt-5.4-mini`, Anthropic Expert/Economy = `claude-sonnet-4-6`/`claude-haiku-4-5`), `TIER_CHOICES` label map, and `estimate_cost_usd()` heuristic. `chat()` now returns a `ChatResult` (content + input/output token counts from provider usage data where available) instead of a bare string; per-call usage is also logged to stderr.
- **`debate.py`** — Added `truncate_transcript_block()` and applied it inside `format_round_transcript()` so Round 1/Round 2 blocks replayed into later prompts are capped at 800 characters (speaker labels always preserved; the live on-screen transcript is unaffected). `_complete()` now passes `max_tokens=512` for experts and `768` for the moderator, and reports `CallUsage` via an optional `on_usage` callback threaded through `advance_debate_step()` / `run_debate()`.
- **`personas.py`** — Tightened expert word bands from 150–250 to 120–180 words; moderator cap reduced from 400 to 350 words.
- **`app.py`** — Replaced the single Provider selectbox with a tiered "Provider tier" selectbox (`OpenAI (Expert)`, `OpenAI (Economy)`, `Anthropic (Expert)`, `Anthropic (Economy)`); selecting a tier updates the Model field default while still allowing manual override. Added a sidebar "Estimated cost" metric (rough, usage-based) shown after a debate completes.
- **`tests/test_debate.py`** — Added unit tests for `truncate_transcript_block()` and truncation behavior inside `format_round_transcript()` (no live API calls).
- **`README.md`** — Added a "Provider Tiers and Cost" section documenting Expert vs Economy models, trade-offs, and the cost controls in place.
- Added **`.claude/launch.json`** (dev tooling, not part of the shipped app) to run `streamlit run app.py` for local preview during development.

### Verification performed

- `pytest tests/` — 7/7 passing.
- Manually exercised the sidebar in a running Streamlit instance: confirmed all four tier options render, and selecting each updates the Model field to the correct default (`gpt-5.4`, `gpt-5.4-mini`, `claude-sonnet-4-6`, `claude-haiku-4-5`).
- **Not verified:** an actual end-to-end debate run against live OpenAI/Anthropic APIs (no API keys in this environment), so the ≤6¢/run Economy-tier benchmark (AC-2) has not been measured against a provider dashboard.

### Files

| Path | Action |
| --- | --- |
| `llm_client.py` | Updated (`max_tokens`, tiered models, `ChatResult`, cost estimate) |
| `debate.py` | Updated (transcript truncation, per-call `max_tokens`, usage callback) |
| `personas.py` | Updated (tighter word limits) |
| `app.py` | Updated (tiered provider selector, estimated cost metric) |
| `tests/test_debate.py` | Updated (truncation tests) |
| `README.md` | Updated |
| `.claude/launch.json` | Added |
| `Documentation/PHASE-CHANGELOG.md` | Updated |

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
