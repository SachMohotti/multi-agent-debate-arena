# Multi-Agent Domain Expert Debate Arena

A local Streamlit application that simulates a structured debate between three domain expert agents to help you work through complex decisions. Pose a hard problem—such as whether to move authentication to a third-party provider—and watch experts argue their positions before a moderator synthesizes a final recommendation.

## Objective

The app runs a multi-round debate driven by distinct expert personas (for example: Technical Architect, Security Lead, Product Manager). Each round builds on the last until a moderator agent consolidates the discussion into actionable next steps.

## Tech Stack

| Layer | Choice |
| --- | --- |
| Language | Python |
| UI | [Streamlit](https://streamlit.io/) |
| LLM | OpenAI (GPT-4o) or Anthropic (Claude 3.5 Sonnet) via standard API |
| State | Streamlit session state |

## Core Features

- **Topic input** — Text area for your “hard decision” question.
- **Persona configuration** — Pre-defined system prompts for three experts plus a moderator.
- **Sequential debate loop**
  - **Round 1:** Each expert gives an initial take.
  - **Round 2:** Experts critique and respond to one another.
  - **Round 3:** The moderator synthesizes the debate into a final recommendation.
- **Real-time streaming** — Thoughts and responses appear as they are generated.
- **API configuration** — Sidebar for API key and provider selection.

## Expert Personas

| Role | Focus |
| --- | --- |
| **Architect** | Scalability, technical debt, infrastructure |
| **Security** | Vulnerabilities, compliance, data privacy |
| **Product** | Time-to-market, user experience, ROI |
| **Moderator** | Consensus and actionable next steps (Round 3 only) |

Debate API calls run **sequentially** so the flow stays simple and stateful across rounds.

## UI Layout

- **Sidebar** — API key and expert/provider settings.
- **Main area** — Chat-like transcript of the debate.
- **Bottom** — Final synthesis in a distinct panel (separate background) after the moderator round.

## Getting Started

> Phase 0: application code is not yet in this repository. See [PRDs/Phase-0_Initial.md](PRDs/Phase-0_Initial.md) for the full product spec.

**Prerequisites**

- Python 3.10+
- An API key for [OpenAI](https://platform.openai.com/) and/or [Anthropic](https://console.anthropic.com/)

**Planned setup** (once the app is implemented)

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

Configure your provider and API key in the sidebar when the app starts.

## Project Structure

| Path | Description |
| --- | --- |
| `PRDs/Phase-0_Initial.md` | Phase 0 product requirements |
| `README.md` | This file |

## License

Add a license file when you are ready to publish the project.
