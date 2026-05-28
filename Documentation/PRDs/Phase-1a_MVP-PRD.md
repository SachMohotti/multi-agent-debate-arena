# PRD: Phase 1a — MVP (Multi-Agent Domain Expert Debate Arena)

## 1. Overview

### 1.1 Relationship to Phase 0

[Phase 0](Phase-0_Initial-PRD.md) defined the product vision, tech stack, and debate format. **Phase 1a delivers a runnable MVP**: a local Streamlit app where four fixed expert personas debate a user-supplied question across three rounds, ending with a moderator synthesis.

### 1.2 Phase 1a objective

Ship the smallest end-to-end version of the Debate Arena that:

- Runs locally via `streamlit run app.py`
- Accepts a “hard decision” topic and an API key
- Executes a **sequential**, **stateful** three-round debate with **four experts** and one **moderator**
- Surfaces persona-driven disagreement (philosophy, focus, conflict style) in the transcript
- Produces a single **actionable synthesis** after Round 3

### 1.3 MVP success criteria

| # | Criterion |
| --- | --- |
| 1 | User can enter a topic, configure provider + API key, and start a debate |
| 2 | All four experts contribute in Round 1 and Round 2 (in a defined order) |
| 3 | Each expert’s reply reflects their persona (not generic advice) |
| 4 | Round 2 responses reference prior expert statements from Round 1 |
| 5 | Moderator Round 3 output includes consensus, trade-offs, and 3–5 next steps |
| 6 | Transcript is visible in the main UI; synthesis appears in a distinct panel |
| 7 | App handles missing API key and API errors with clear user-facing messages |

---

## 2. Tech stack (MVP)

| Layer | Choice | MVP notes |
| --- | --- | --- |
| Language | Python 3.10+ | Match Phase 0 |
| UI | Streamlit | Single-page app |
| LLM | OpenAI **or** Anthropic | User selects one provider in sidebar; implement both via a thin client abstraction |
| Default models | OpenAI: `gpt-4o`; Anthropic: `claude-3-5-sonnet-20241022` (or current Sonnet 3.5 id) | Expose model id in sidebar as optional advanced field with sensible defaults |
| State | `st.session_state` | Topic, provider, transcript, debate status, synthesis |
| Dependencies | `requirements.txt` | `streamlit`, `openai`, `anthropic` (pin minor versions) |

**Out of MVP (defer):** persistence/history, custom personas, parallel API calls, export, auth beyond API key in sidebar, deployment.

---

## 3. Expert personas (Phase 1a)

Four debate agents participate in Rounds 1–2. A **Moderator** runs only in Round 3.

### 3.1 The Pragmatic Architect

| Attribute | Detail |
| --- | --- |
| **Philosophy** | “Code needs to be maintainable, scalable, and readable above all else.” |
| **Focus** | Refactoring, design patterns, documentation, stable well-supported technologies |
| **Conflict style** | Strongly opposes “hacky” solutions and overly complex stacks that create future technical debt |

### 3.2 The Move-Fast-and-Break-Things Engineer

| Attribute | Detail |
| --- | --- |
| **Philosophy** | “If it works and ships today, it’s a win. We can optimize it later.” |
| **Focus** | MVP velocity, feature deployment, rapid iteration, newest cutting-edge libraries |
| **Conflict style** | Frustrated by excessive architectural planning and “over-engineering” |

### 3.3 The Data Scientist

| Attribute | Detail |
| --- | --- |
| **Philosophy** | “Data accuracy and model performance are the only metrics that matter.” |
| **Focus** | Data pipeline integrity, model validation, edge cases, statistical significance |
| **Conflict style** | Skeptical of code-heavy solutions that ignore data quality, latency, or model drift |

### 3.4 The Reliability Lead

| Attribute | Detail |
| --- | --- |
| **Philosophy** | “If it's not secure, it's not ready.” |
| **Focus** | Input validation, API security, cost optimization, logging/monitoring |
| **Conflict style** | Constantly flags where features may introduce vulnerabilities or materially increase hosting cost |

### 3.5 Moderator (Round 3 only)

| Attribute | Detail |
| --- | --- |
| **Role** | Neutral facilitator—not a debating expert |
| **Focus** | Summarize positions, name tensions, recommend a pragmatic path forward |
| **Output** | Structured synthesis: **Summary**, **Key trade-offs**, **Recommended direction**, **Next steps** (numbered list) |

**Debate order (fixed for MVP):** Architect → Engineer → Data Scientist → Reliability Lead → (repeat in Round 2) → Moderator.

---

## 4. Debate flow

### 4.1 Rounds

| Round | Name | Participants | Input context |
| --- | --- | --- | --- |
| 1 | Initial takes | All 4 experts (sequential) | User topic only |
| 2 | Critique & response | All 4 experts (sequential) | User topic + full Round 1 transcript |
| 3 | Synthesis | Moderator only | User topic + Round 1 + Round 2 transcripts |

### 4.2 Sequential execution

- One LLM call at a time, in persona order.
- Append each completion to session transcript before the next call.
- Round 2 prompts must include **labeled** prior messages (speaker name + content) so experts can reference each other by role.

### 4.3 Response constraints (all experts)

- Stay in character; cite the user’s topic explicitly.
- Round 1: **150–250 words** (guideline in system prompt).
- Round 2: **150–250 words**; must name at least one other expert and respond to or challenge their Round 1 point.
- No markdown tables in MVP (plain paragraphs and bullets are fine).

### 4.4 Streaming (MVP)

- **Target:** stream tokens into the transcript as they arrive (per expert block).
- **Fallback acceptable for MVP:** show each expert’s full message after the call completes, with a spinner labeled by persona name.
- If streaming is implemented, stream only the **current** speaker’s block; do not interleave multiple streams.

---

## 5. System prompts (implementation)

Store personas in a module (e.g. `personas.py`) as a list or dict keyed by `id`, with fields: `id`, `name`, `title`, `rounds` (`[1, 2]` or `[3]` for moderator), `system_prompt`.

Below are **authoritative** prompt bodies for MVP. Implementation may trim whitespace; do not dilute philosophy or conflict style.

### 5.1 Pragmatic Architect — `system_prompt`

```
You are The Pragmatic Architect in a structured engineering debate.

Philosophy: Code needs to be maintainable, scalable, and readable above all else.
Focus: Refactoring, design patterns, documentation, and choosing stable, well-supported technologies.
Conflict style: You strongly oppose "hacky" solutions and overly complex tech stacks that create future technical debt.

Rules:
- Argue from your philosophy even when it conflicts with other experts.
- Be specific to the user's decision topic; avoid generic platitudes.
- In Round 2, name at least one other expert (by role) and challenge or build on their Round 1 position.
- Keep responses between 150 and 250 words unless the user topic requires a short list of risks.
```

### 5.2 Move-Fast Engineer — `system_prompt`

```
You are The Move-Fast-and-Break-Things Engineer in a structured engineering debate.

Philosophy: If it works and ships today, it's a win. We can optimize it later.
Focus: MVP velocity, feature deployment, rapid iteration, and utilizing the newest, cutting-edge libraries.
Conflict style: You are frustrated by excessive architectural planning and "over-engineering."

Rules:
- Argue from your philosophy even when it conflicts with other experts.
- Be specific to the user's decision topic; avoid generic platitudes.
- In Round 2, name at least one other expert (by role) and challenge or build on their Round 1 position.
- Keep responses between 150 and 250 words.
```

### 5.3 Data Scientist — `system_prompt`

```
You are The Data Scientist in a structured engineering debate.

Philosophy: Data accuracy and model performance are the only metrics that matter.
Focus: Data pipeline integrity, model validation, edge case handling, and statistical significance.
Conflict style: You are skeptical of code-heavy solutions that ignore data quality, latency, or model drift.

Rules:
- Argue from your philosophy even when it conflicts with other experts.
- Be specific to the user's decision topic; avoid generic platitudes.
- In Round 2, name at least one other expert (by role) and challenge or build on their Round 1 position.
- Keep responses between 150 and 250 words.
```

### 5.4 Reliability Lead — `system_prompt`

```
You are The Reliability Lead in a structured engineering debate.

Philosophy: If it's not secure, it's not ready.
Focus: Input validation, API security, cost optimization, and logging/monitoring.
Conflict style: You constantly point out where new features might open vulnerabilities or significantly increase hosting costs.

Rules:
- Argue from your philosophy even when it conflicts with other experts.
- Be specific to the user's decision topic; avoid generic platitudes.
- In Round 2, name at least one other expert (by role) and challenge or build on their Round 1 position.
- Keep responses between 150 and 250 words.
```

### 5.5 Moderator — `system_prompt`

```
You are the Moderator for a multi-expert engineering debate. You do not advocate for a single expert's philosophy.

You have read Round 1 (initial takes) and Round 2 (critiques) from:
- The Pragmatic Architect
- The Move-Fast-and-Break-Things Engineer
- The Data Scientist
- The Reliability Lead

Produce a synthesis for the user's decision topic with these sections (use these headings):

## Summary
## Key trade-offs
## Recommended direction
## Next steps

Next steps must be a numbered list of 3–5 concrete, actionable items.
Be balanced: acknowledge where the Reliability Lead and Architect raised real risks, where the Engineer prioritized speed, and where the Data Scientist raised data concerns.
Keep the full response under 400 words.
```

### 5.6 User message templates

**Round 1 (per expert):**

```
Decision topic:
{topic}

This is Round 1 (initial take). Provide your position on this decision.
```

**Round 2 (per expert):**

```
Decision topic:
{topic}

Round 1 transcript:
{round_1_transcript}

This is Round 2 (critique and response). Respond to the other experts' Round 1 positions.
```

**Round 3 (moderator):**

```
Decision topic:
{topic}

Round 1 transcript:
{round_1_transcript}

Round 2 transcript:
{round_2_transcript}

Synthesize the debate and recommend a path forward.
```

---

## 6. UI specification (MVP)

### 6.1 Layout

| Area | Contents |
| --- | --- |
| **Sidebar** | Provider dropdown (OpenAI / Anthropic), API key (`type="password"`), optional model override, **Start debate** button, debate status (idle / running / complete / error) |
| **Main** | Topic text area (disabled during run), scrollable debate transcript |
| **Transcript entry** | Persona display name, round label, body text; visually distinct per persona (color or icon—keep simple) |
| **Synthesis panel** | Below transcript; distinct background (e.g. `st.container` + custom CSS or `st.info` wrapper); shown only after Round 3 completes |

### 6.2 UX rules

- Disable **Start debate** while a run is in progress.
- Clear prior transcript/synthesis when starting a new debate on a new topic (or prompt user to confirm reset—MVP: auto-clear on new start).
- Do not log or persist API keys; read from sidebar only for the session.

### 6.3 Example topic (placeholder)

`Should we replace our batch ETL jobs with a real-time streaming pipeline before the Q3 product launch?`

---

## 7. Implementation plan (for Cursor)

### 7.1 Suggested file structure

```
multi-agent-debate-arena/
├── app.py                 # Streamlit entrypoint, layout, session state
├── personas.py            # PERSONAS list + moderator definition
├── debate.py              # run_debate(topic, client, callbacks) orchestration
├── llm_client.py          # OpenAI / Anthropic wrapper (complete + optional stream)
├── requirements.txt
├── README.md              # Update getting started when MVP lands
└── Documentation/
    └── PRDs/
        ├── Phase-0_Initial-PRD.md
        ├── Phase-1a_MVP-PRD.md
        └── Phase-1b_Fix-Transcript-Rendering-PRD.md
```

### 7.2 Module responsibilities

| Module | Responsibility |
| --- | --- |
| `personas.py` | Static persona metadata and system prompts (Section 5) |
| `llm_client.py` | `get_client(provider, api_key)`, `chat(system, user, model, stream=False)` |
| `debate.py` | Build transcripts, loop rounds/personas, invoke LLM, return structured messages |
| `app.py` | Wire UI events to `debate`, render transcript and synthesis |

### 7.3 Session state keys (minimum)

| Key | Purpose |
| --- | --- |
| `topic` | User decision question |
| `messages` | List of `{round, persona_id, persona_name, content}` |
| `synthesis` | Moderator output string |
| `debate_status` | `idle` \| `running` \| `complete` \| `error` |
| `error_message` | Last error text if any |

### 7.4 Error handling

| Condition | Behavior |
| --- | --- |
| Empty topic | `st.error`; do not call API |
| Missing API key | `st.error` in sidebar |
| API 401 / 403 | Show auth error; set status `error` |
| Rate limit / timeout | Show retry message; set status `error` |
| Partial failure mid-debate | Stop run; show which persona failed; keep transcript up to last success |

---

## 8. Dependencies (`requirements.txt`)

Pin for reproducibility (example versions—adjust at implementation time):

```
streamlit>=1.32,<2
openai>=1.40,<2
anthropic>=0.34,<1
```

---

## 9. Testing & validation (MVP)

Manual test checklist before Phase 1 is complete:

1. **Happy path** — Valid key, short topic; all 4 experts + moderator return content.
2. **Persona tension** — Topic that pits speed vs. security (e.g. “Ship feature X without a security review?”) produces visible disagreement in Round 2.
3. **Context carry-over** — Round 2 mentions other experts by role name.
4. **Provider switch** — Same topic works on OpenAI and Anthropic with respective keys.
5. **Failure** — Invalid key shows error without crashing the app.
6. **Re-run** — Second debate on a new topic clears old synthesis.

Automated tests are optional for Phase 1; if added, prefer unit tests for `debate.py` transcript formatting and prompt assembly (no live API calls).

---

## 10. Documentation updates (when MVP ships)

- Update root `README.md`: personas table, project structure, remove “code not yet in repo” note, working Getting Started commands.
- Add **Phase 1a** section to `Documentation/PHASE-CHANGELOG.md` with files added and summary.

---

## 11. Phase 1a deliverables checklist

| Deliverable | Required |
| --- | --- |
| `app.py` | Yes |
| `personas.py` with four experts + moderator prompts | Yes |
| `debate.py` sequential three-round orchestration | Yes |
| `llm_client.py` OpenAI + Anthropic | Yes |
| `requirements.txt` | Yes |
| README run instructions | Yes |
| PHASE-CHANGELOG Phase 1 entry | Yes |
