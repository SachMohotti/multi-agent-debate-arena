# PRD: Phase 4a — Continue Conversation After Debate

## 1. Overview

### 1.1 Status

| Field | Value |
| --- | --- |
| **Phase** | 4a |
| **Type** | Feature |
| **Implementation** | Not started |
| **Depends on** | Phase 1 complete; [Phase 3a](Phase-3a_Synthesis-Export-PRD.md) optional; [Phase 3b](Phase-3b_Configurable-Agents-PRD.md) / [3c](Phase-3c_Custom-Agents-PRD.md) recommended so roster is stable |

### 1.2 Summary

After the moderator synthesis, the user can **ask follow-up questions** in a chat-style thread. The app continues the session with additional LLM calls, using debate context (topic, transcript summary, synthesis) so answers stay grounded in the completed debate.

### 1.3 Product decision (MVP for 4a)

**Single continuation agent: Moderator** — The user chats with the Moderator persona only. Experts do not re-debate unless a future phase adds multi-agent follow-up.

### 1.4 Success criteria

| # | Criterion |
| --- | --- |
| 1 | After `debate_status == "complete"`, a follow-up input appears |
| 2 | User message + moderator reply append to a **continuation thread** below synthesis |
| 3 | Each follow-up is one non-streaming API call |
| 4 | **Start debate** on a new topic clears continuation thread |
| 5 | API key and provider from sidebar apply to follow-ups |

---

## 2. Requirements

### 2.1 UI

| ID | Requirement |
| --- | --- |
| UI-1 | Section **Continue with Moderator** visible only when debate complete |
| UI-2 | `st.chat_input` or text area + Send for user follow-up |
| UI-3 | Render thread as chat messages (user vs moderator), markdown body |
| UI-4 | Disable follow-up while a request is in flight; show spinner |
| UI-5 | Re-enable **Start debate** when complete (clears thread on new debate) |

### 2.2 Context assembly

| ID | Requirement |
| --- | --- |
| CX-1 | System prompt: Moderator + instruction that debate is complete; answer concisely; cite prior synthesis |
| CX-2 | First user message in API call includes: decision topic, **full synthesis**, optional **compressed transcript** (see CX-3) |
| CX-3 | Transcript in context: either last N messages or truncated blocks (reuse Phase 2a truncation helpers) to stay under token budget |
| CX-4 | Subsequent follow-ups: include prior continuation messages in multi-turn user/assistant history |
| CX-5 | `max_tokens` for follow-up: **512** default |

### 2.3 Session state

| ID | Requirement |
| --- | --- |
| ST-1 | `continuation_messages: list[{role, content}]` where role is `user` \| `assistant` |
| ST-2 | `continuation_status: idle \| running \| error` |
| ST-3 | On new debate start: clear `continuation_messages` |

### 2.4 LLM client

| ID | Requirement |
| --- | --- |
| LL-1 | Add `chat_multi(provider, api_key, model, system, messages: list[{role, content}])` or pass prior turns in a single structured user block if avoiding multi-turn API |
| LL-2 | Prefer provider-native multi-turn messages array where supported |

### 2.5 Cost and limits

| ID | Requirement |
| --- | --- |
| CO-1 | Cap **10** follow-up turns per debate session (user messages) |
| CO-2 | Sidebar note: “Each follow-up uses additional API credits.” |

---

## 3. Implementation plan

### 3.1 Suggested flow

```mermaid
sequenceDiagram
    participant User
    participant App as app.py
    participant LLM as llm_client

    Note over User,LLM: Debate complete
    User->>App: Follow-up question
    App->>App: Build context topic synthesis transcript
    App->>LLM: Moderator multi-turn or augmented prompt
    LLM-->>App: Reply
    App->>App: Append to continuation_messages
    App->>User: Render chat thread
```

### 3.2 Module changes

| Module | Change |
| --- | --- |
| `app.py` | Continuation UI, state, handlers |
| `llm_client.py` | Multi-turn chat helper |
| `debate.py` or `continuation.py` | `build_moderator_followup_context(...)` |
| `personas.py` | Optional `MODERATOR_FOLLOWUP` prompt variant |

---

## 4. Acceptance criteria

| # | Test | Pass condition |
| --- | --- | --- |
| AC-1 | Complete debate | Follow-up section visible |
| AC-2 | Ask question | Moderator reply references synthesis/topic |
| AC-3 | Multi-turn | Second question sees first Q&A |
| AC-4 | New debate | Continuation cleared |
| AC-5 | 11th follow-up | Blocked with message |
| AC-6 | No key | Error without crash |
| AC-7 | During initial debate | No follow-up UI |

---

## 5. Non-goals (Phase 4a)

- User @-mentioning individual experts for rebuttal
- Continuing debate with new Round 2 among experts
- Persisting threads across browser sessions
- Streaming responses

---

## 6. Deliverables checklist

| Deliverable | Required |
| --- | --- |
| `llm_client.py` multi-turn support | Yes |
| `app.py` continuation UI + state | Yes |
| Context builder module/function | Yes |
| `README.md` continue conversation | Yes |
| `Documentation/PHASE-CHANGELOG.md` Phase 4a entry | Yes |

---

## 7. Documentation updates (when 4a ships)

- **PHASE-CHANGELOG.md** — Phase 4 complete (4a).
- **README.md** — Post-debate moderator Q&A.

---

## 8. Future extensions (Phase 4+)

- Select which expert answers follow-up
- Branching: “Re-run Round 2 with constraint X”
- Export continuation thread to markdown ([Phase 3a](Phase-3a_Synthesis-Export-PRD.md) pattern)
