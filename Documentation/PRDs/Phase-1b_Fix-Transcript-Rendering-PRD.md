# PRD: Phase 1b — Nine Non-Streaming API Calls (One Message per Call)

## 1. Overview

### 1.1 Status

| Field | Value |
| --- | --- |
| **Phase** | 1b (follow-on work unit — separate from [Phase-1a_MVP-PRD.md](Phase-1a_MVP-PRD.md)) |
| **Type** | Bugfix / simplification |
| **Implementation** | Not started (this document specifies the fix only) |

### 1.2 Summary

A full debate must use **exactly nine simple, non-streaming LLM API calls**—one per expert per round (8) plus one moderator synthesis (1). Each call returns a complete response; the UI shows **one message block per call**. The current implementation uses token streaming and per-token UI updates, which produces duplicate transcript cards. This PRD removes streaming end-to-end and fixes transcript rendering.

### 1.3 Product decision

**LLM streaming is not required for this application.** Debates are short, sequential, and turn-based. Non-streaming requests are simpler, easier to debug, and map 1:1 to transcript entries.

### 1.4 Relationship to Phase 1a MVP PRD

This is a **separate PRD for a separate work unit**. [Phase-1a_MVP-PRD.md](Phase-1a_MVP-PRD.md) remains unchanged when this fix ships—it records the MVP as originally specified (including optional streaming in §4.4).

- **This document** is the sole spec for the fix: nine non-streaming API calls, one UI block per call.
- Where the MVP PRD allowed token streaming, this fix **supersedes that for implementation only**; do not edit the MVP PRD to reflect the fix.
- MVP §4.2 (“append each completion before the next call”) aligns with waiting for each non-streaming response before the next call.

---

## 2. Problem statement

### 2.1 Observed behavior (bug)

When **Start debate** runs with `use_streaming=True`:

1. The first expert shows an **empty** message card.
2. As tokens arrive, **additional** cards appear: one word, then two words, and so on.
3. The pattern repeats for every expert and the moderator.
4. The transcript grows to **far more than nine** visible blocks.

### 2.2 Expected behavior

| # | Rule |
| --- | --- |
| 1 | A full debate performs **exactly 9** LLM API calls (non-streaming). |
| 2 | Each call produces **exactly one** UI block when it completes. |
| 3 | **8** blocks in the debate transcript (4 experts × 2 rounds) + **1** moderator synthesis panel. |
| 4 | No empty placeholder cards; no per-token UI updates. |
| 5 | No duplicate cards for the same `persona_id` + `round`. |

### 2.3 Nine API calls (authoritative)

| Call # | Round | Speaker | UI destination |
| --- | --- | --- | --- |
| 1 | 1 | The Pragmatic Architect | Transcript |
| 2 | 1 | The Move-Fast-and-Break-Things Engineer | Transcript |
| 3 | 1 | The Data Scientist | Transcript |
| 4 | 1 | The Reliability Lead | Transcript |
| 5 | 2 | The Pragmatic Architect | Transcript |
| 6 | 2 | The Move-Fast-and-Break-Things Engineer | Transcript |
| 7 | 2 | The Data Scientist | Transcript |
| 8 | 2 | The Reliability Lead | Transcript |
| 9 | 3 | Moderator | Synthesis panel |

Calls run **sequentially**. Call *n+1* starts only after call *n* returns a full response.

---

## 3. Root cause analysis

### 3.1 Primary cause: Token streaming drives UI re-renders

`debate.py` uses `_complete_with_stream` and `on_token` callbacks. `app.py` calls `render_transcript(live=…)` on every token, and each call creates new `st.markdown` elements. Streamlit **appends** elements within a single script run rather than replacing prior ones.

### 3.2 Contributing causes

| Cause | Location | Effect |
| --- | --- | --- |
| `use_streaming=True` in `run_debate_ui` | `app.py` | Enables token callbacks |
| `on_message_start` renders empty live card | `app.py` | Extra card before content exists |
| `on_token` re-renders full transcript | `app.py` | One new card per token |
| `chat(..., stream=True)` and stream iterators | `llm_client.py` | Unnecessary complexity for this app |

### 3.3 Fix direction

Remove streaming from the **API layer**, **orchestration layer**, and **UI layer**. Use nine blocking `chat(..., stream=False)` calls; append one message to state after each completes.

---

## 4. Goals and non-goals

### 4.1 Goals

- **9** non-streaming API calls per debate.
- **9** user-visible response blocks (8 transcript + 1 synthesis).
- Spinner or status text while each call is in flight—no partial transcript cards.
- Simpler `llm_client.py`, `debate.py`, and `app.py`.

### 4.2 Non-goals

- Token or character streaming in the UI or API.
- Changing persona prompts, debate rounds, or provider support.
- Parallel API calls or persisted debate history.

---

## 5. Solution (required approach)

### 5.1 Nine simple API calls

| Layer | Change |
| --- | --- |
| **`llm_client.py`** | Use non-streaming requests only. Remove `stream=True` paths and stream iterators (or leave unused code deleted). `chat()` returns `str`. |
| **`debate.py`** | Remove `_complete_with_stream`, `on_token`, and `use_streaming`. Each persona turn: one `chat(..., stream=False)` → one `DebateMessage` → `on_message_complete` (optional). |
| **`app.py`** | Remove `live_state`, `on_token`, and live rendering. Show `st.spinner` (or sidebar status) per call; append one card after each response; final `st.rerun()` paints transcript. |

### 5.2 UI during debate

- **While a call runs:** show spinner, e.g. `with st.spinner(f"{persona.name} — Round {n}…"):` wrapping the single `chat` invocation.
- **After a call completes:** append to `st.session_state.messages` (experts) or `st.session_state.synthesis` (moderator).
- **Do not** call `render_transcript()` inside per-token callbacks (there will be none).

### 5.3 Optional: render strategy

Either:

- **A.** Update session state during the run but render transcript only on final `st.rerun()` (simplest), or  
- **B.** Append one card per `on_message_complete` without re-looping `st.markdown` over all prior messages in a way that duplicates elements.

Prefer **A** if in-run rendering continues to duplicate elements.

---

## 6. Functional requirements

### 6.1 API and orchestration

| ID | Requirement |
| --- | --- |
| API-1 | Each debate issues exactly **9** LLM requests. |
| API-2 | All requests use **non-streaming** mode (`stream=False` or equivalent). |
| API-3 | No `on_token` callback in `run_debate`. |
| API-4 | Order matches §2.3; each call receives correct prior transcript context. |

### 6.2 Transcript rendering

| ID | Requirement |
| --- | --- |
| TR-1 | After debate completes, transcript has **8** messages with unique `(round, persona_id)`. |
| TR-2 | Synthesis panel has **1** moderator block. |
| TR-3 | No `render_transcript(live=…)` or per-token `st.markdown` during a call. |
| TR-4 | Moderator output is not duplicated as a 9th expert card in the transcript. |

### 6.3 Loading / progress

| ID | Requirement |
| --- | --- |
| TR-5 | User sees which persona is being called (spinner or status). |
| TR-6 | **Start debate** disabled while `debate_status == "running"`. |

### 6.4 Error handling

| ID | Requirement |
| --- | --- |
| TR-7 | On failure at call *k*, transcript contains at most *k−1* completed expert messages; no orphan empty cards. |
| TR-8 | Existing `LLMError` behavior unchanged. |

---

## 7. Technical specification (implementation guide)

### 7.1 Files to change

| File | Changes |
| --- | --- |
| `llm_client.py` | Non-streaming only; remove stream helpers. |
| `debate.py` | Remove streaming params/callbacks; nine `chat()` calls via shared helper. |
| `app.py` | Remove `on_token`, `live_state`, live render path; spinner per call. |
| `README.md` | Remove “streaming responses” if present (user-facing docs only). |

### 7.2 `debate.py` contract (after fix)

| Callback | When fired | UI responsibility |
| --- | --- | --- |
| `on_message_start` | Before API call | Spinner / status only (optional) |
| `on_message_complete` | After full non-streaming response | Append **one** message dict |

**Removed:** `on_token`, `use_streaming`, `_complete_with_stream`.

### 7.3 `llm_client.py` contract (after fix)

```python
def chat(provider, api_key, model, system, user) -> str:
    """Single non-streaming completion. Raises LLMError on failure."""
```

No `stream` parameter.

### 7.4 Suggested `app.py` flow

1. Validate topic and API key.
2. Clear `messages` and `synthesis`; set `debate_status = "running"`.
3. Call `run_debate(...)` with only `on_message_start` / `on_message_complete` (or no callbacks; update state inside `debate.py` and rerun once).
4. Set `debate_status = "complete"`; `st.rerun()`.
5. Main body renders transcript and synthesis from session state (single render pass).

---

## 8. Acceptance criteria

| # | Test | Pass condition |
| --- | --- | --- |
| AC-1 | Full debate | Exactly **8** expert cards + **1** synthesis |
| AC-2 | Network trace or logging | Exactly **9** API requests, none with `stream=true` |
| AC-3 | During first expert call | No transcript cards until response returns (spinner only) |
| AC-4 | Long response (~200 words) | Still **one** card for that expert |
| AC-5 | Re-run debate | Count resets to 8 + 1 |
| AC-6 | API error on call 3 | ≤ 2 expert cards; no empty orphans |
| AC-7 | Code review | No `on_token`, no `stream=True` in debate path |

---

## 9. Verification steps

1. Run `streamlit run app.py` with a valid API key.
2. Confirm nine requests in provider dashboard or temporary logging.
3. Complete a debate; count **8** transcript cards and **1** synthesis.
4. Watch UI during call 1: no cards until the first response completes.
5. Grep codebase: no `use_streaming=True`, no `on_token` in `app.py` / `debate.py`.

---

## 10. Deliverables checklist

| Deliverable | Required |
| --- | --- |
| Non-streaming `llm_client.py` | Yes |
| `debate.py` — nine calls, no streaming | Yes |
| `app.py` — one block per call, no token UI | Yes |
| Manual verification per §9 | Yes |
| Update `Documentation/PHASE-CHANGELOG.md` | Yes |
| Update `README.md` (remove streaming feature) | Yes |

---

## 11. Documentation updates (when fix ships)

Update only documents tied to **this** work unit:

- **PHASE-CHANGELOG.md** — Note removal of LLM streaming; nine non-streaming API calls; transcript fix complete.
- **README.md** — Core features list without “streaming responses.”

**Do not update** [Phase-1a_MVP-PRD.md](Phase-1a_MVP-PRD.md). Separate PRDs are separate work units; the MVP PRD stays as the historical MVP specification.

---

## 12. Appendix: Current vs target flow

```mermaid
sequenceDiagram
    participant UI as app.py
    participant Debate as debate.py
    participant LLM as llm_client

    Note over UI,LLM: Current (buggy)
    loop Per expert (streaming)
        Debate->>LLM: chat stream=True
        loop Each token
            LLM-->>Debate: token
            Debate->>UI: on_token
            UI->>UI: st.markdown (new card)
        end
    end

    Note over UI,LLM: Target
    loop Calls 1 to 9
        UI->>UI: spinner (persona name)
        Debate->>LLM: chat stream=False
        LLM-->>Debate: full response
        Debate->>UI: append 1 message
    end
    UI->>UI: st.rerun — render 8 + 1 blocks
```
