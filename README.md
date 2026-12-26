# Multi-Agent Domain Expert Debate Arena

A local Streamlit application that simulates a structured debate between four domain expert agents to help you work through complex engineering decisions. Pose a hard problem, such as whether to replace batch ETL with streaming before a launch, and watch the experts argue their positions before a moderator synthesises a final recommendation.

![Debate Arena screenshot](Documentation/screenshot.png)

**Live demo:** https://www.loom.com/share/c6d804152d9043bb9f65491fa87d2877

## Objective

The app runs a multi-round debate driven by distinct expert personas. Each round builds on the last until a moderator agent consolidates the discussion into actionable next steps.

## Tech Stack

| Layer | Choice |
| --- | --- |
| Language | Python 3.10+ |
| UI | [Streamlit](https://streamlit.io/) |
| LLM | OpenAI or Anthropic APIs, with an Expert and an Economy tier for each (see below) |
| State | Streamlit session state |

## Core Features

- **Topic input:** Text area for your “hard decision” question.
- **Four expert personas:** Fixed roles with distinct philosophies and conflict styles.
- **Sequential debate loop**
  - **Round 1:** Each expert gives an initial take.
  - **Round 2:** Experts critique and respond to one another.
  - **Round 3:** The moderator synthesises the debate into a final recommendation.
- **API configuration:** Sidebar for API key, provider tier, and model selection.
- **Cost controls:** Capped output tokens, tightened persona word limits, and Round 2–3 transcript truncation keep spend down without changing the debate structure.

## Expert Personas

| Role | Philosophy (summary) |
| --- | --- |
| **Pragmatic Architect** | Maintainable, scalable, readable code; opposes hacky stacks and tech debt |
| **Move-Fast Engineer** | Ship today, optimise later; frustrated by over-engineering |
| **Data Scientist** | Data accuracy and model performance above all; skeptical of code-heavy fixes |
| **Reliability Lead** | If it’s not secure, it’s not ready; flags vulnerabilities and cost |
| **Moderator** | Neutral synthesis with trade-offs and next steps (Round 3 only) |

Debate API calls run **sequentially** in a fixed order so context carries across rounds.

## Provider Tiers and Cost

Each provider offers an **Expert** and an **Economy** tier, selectable in the sidebar:

| Tier | OpenAI model | Anthropic model | Trade-off |
| --- | --- | --- | --- |
| **Expert** | `gpt-5.4` | `claude-sonnet-4-6` | Highest quality reasoning and Round 2 rebuttals; highest cost per run |
| **Economy** | `gpt-5.4-mini` | `claude-haiku-4-5` | Noticeably cheaper per run; responses are shorter and less nuanced but still complete all 9 calls |

Selecting a tier sets the sidebar **Model** field to that tier's default; you can still type a different model id to override it.

Tightening the prompts and outputs roughly halved the cost of a full debate (9 calls). Cost is kept down by:

- Capping output tokens per call (512 for experts, 768 for the moderator).
- Tighter persona word limits (120–180 words for experts, ≤350 for the moderator).
- Truncating each speaker's block to 800 characters when replaying Round 1/Round 2 transcripts into later prompts (the on-screen transcript itself is never truncated).

After a debate completes, the sidebar shows a rough **Estimated cost** based on token usage reported by the provider ; treat it as a ballpark, not a bill; check your provider dashboard for actual spend.

## UI Layout

- **Sidebar:** Provider tier, API key, model override, start button, debate status, and estimated cost.
- **Main area:** Topic input and scrollable debate transcript (colour-coded by persona).
- **Bottom:** Final synthesis in a bordered panel after the moderator round.

## Getting Started

**Prerequisites**

- Python 3.10+
- An API key for [OpenAI](https://platform.openai.com/) and/or [Anthropic](https://console.anthropic.com/)

**Setup**

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

Configure your provider and API key in the sidebar, enter a decision topic, and click **Start debate**.

**About API keys:** your key is entered in the sidebar and held only in the Streamlit session for that run. It is never written to disk, logged or committed to the repo.

**Tests** (optional)

```bash
pip install pytest
pytest tests/
```

## Project Structure

| Path | Description |
| --- | --- |
| `app.py` | Streamlit entrypoint |
| `personas.py` | Expert and moderator system prompts |
| `debate.py` | Three-round debate orchestration |
| `llm_client.py` | OpenAI / Anthropic client wrapper |
| `requirements.txt` | Python dependencies |
| `tests/test_debate.py` | Unit tests for transcript helpers |
| `Documentation/PHASE-CHANGELOG.md` | Phase-by-phase change log and roadmap |
| `Documentation/PRDs/Phase-0_Initial-PRD.md` | Phase 0 product requirements |
| `Documentation/PRDs/Phase-1a_MVP-PRD.md` | Phase 1a MVP requirements |
| `Documentation/PRDs/Phase-1b_Fix-Transcript-Rendering-PRD.md` | Phase 1b transcript fix |
| `Documentation/PRDs/Phase-2a_Cost-Optimisation-PRD.md` | Phase 2a cost optimisation |
| `Documentation/PRDs/Phase-2b_Transcript-Formatting-PRD.md` | Phase 2b formatting (planned) |
| `Documentation/PRDs/Phase-3a_Synthesis-Export-PRD.md` | Phase 3a synthesis export (planned) |
| `Documentation/PRDs/Phase-3b_Configurable-Agents-PRD.md` | Phase 3b expert selection (planned) |
| `Documentation/PRDs/Phase-3c_Custom-Agents-PRD.md` | Phase 3c custom agents (planned) |
| `Documentation/PRDs/Phase-4a_Continue-Conversation-PRD.md` | Phase 4a continue conversation (planned) |
| `README.md` | This file |
| `LICENSE` | MIT Licence |

## Licence

Released under the MIT Licence. See `LICENSE` for details.
