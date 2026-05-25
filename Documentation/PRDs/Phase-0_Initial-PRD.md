# PRD: Multi-Agent Domain Expert Debate Arena

## 1. Objective
Build a local Streamlit application that simulates a structured debate between three distinct domain expert agents (e.g., Technical Architect, Security Lead, Product Manager) to solve a complex user-provided problem.

## 2. Tech Stack
- **Language:** Python
- **UI Framework:** Streamlit
- **LLM Integration:** OpenAI (GPT-4o) or Anthropic (Claude 3.5 Sonnet) via standard API.
- **State Management:** Streamlit Session State.

## 3. Core Features
- **Persona Configuration:** Pre-defined system prompts for three experts.
- **Sequential Debate Loop:** - Round 1: Each expert provides an initial take.
    - Round 2: Experts respond to each other's points (Critique).
    - Round 3: A 'Moderator' agent synthesizes the debate into a final recommendation.
- **Real-time Streaming:** Display thoughts as they are generated.
- **Topic Input:** A text area for the user to pose a "Hard Decision" (e.g., "Should we move our auth to a 3rd party provider?").

## 4. Implementation Details (for Cursor)
- **Agent Definitions:** Create a dictionary of personas with specific 'System Prompts'.
- **Concurrency:** Run API calls sequentially for the debate flow to keep logic simple but stateful.
- **UI Layout:** - Sidebar for API Key and Expert selection.
    - Main chat-like interface for the debate transcript.
    - Final 'Synthesis' box at the bottom with a distinct background color.

## 5. Mock System Prompts
- **Architect:** Focuses on scalability, technical debt, and infrastructure.
- **Security:** Focuses on vulnerabilities, compliance, and data privacy.
- **Product:** Focuses on time-to-market, user experience, and ROI.
- **Moderator:** Focuses on finding consensus and actionable next steps.