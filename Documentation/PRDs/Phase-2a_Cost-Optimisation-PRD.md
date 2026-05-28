# PRD: Phase 2a — API Cost Optimisation

## 1. Overview

### 1.1 Status

| Field | Value |
| --- | --- |
| **Phase** | 2a |
| **Type** | Optimisation |
| **Implementation** | Not started |
| **Depends on** | [Phase 1a](Phase-1a_MVP-PRD.md), [Phase 1b](Phase-1b_Fix-Transcript-Rendering-PRD.md) (shipped) |

### 1.2 Summary

A full debate today issues **9** non-streaming LLM calls with premium default models (`gpt-5.4`, `claude-sonnet-4-6`) and **growing input context** (full Round 1 transcript in every Round 2 call; full R1+R2 in the moderator call). Observed cost is approximately **11–12¢ per run**, dominated by model output tokens. Phase 2a reduces cost per run **without** changing the fixed four-expert, three-round debate structure (agent selection and custom personas remain Phase 3), by introducing explicit provider tiers:

- **OpenAI (Expert):** `gpt-5.4`
- **OpenAI (Economy):** `gpt-5.4-mini`
- **Anthropic (Expert):** `claude-sonnet-4-6`
- **Anthropic (Economy):** `claude-haiku-4-5`

### 1.3 Relationship to other phases

| Phase | Scope |
| --- | --- |
| **2a (this PRD)** | Cheaper runs on the same 9-call pipeline |
| [2b](Phase-2b_Transcript-Formatting-PRD.md) | Display polish (orthogonal) |
| [3b](Phase-3b_Configurable-Agents-PRD.md) | Fewer experts ⇒ fewer calls (separate feature) |

### 1.4 Success criteria

| # | Criterion |
| --- | --- |
| 1 | Same topic + provider, cost per full debate is **≤ 6¢** on OpenAI default economy preset (or documented equivalent), measured via provider dashboard or in-app estimate |
| 2 | Debate quality remains usable: all 9 calls complete; Round 2 still references other experts; moderator synthesis retains required sections |
| 3 | No increase in API call count (still exactly 9) |
| 4 | User can select provider tier explicitly (`OpenAI (Expert)`, `OpenAI (Economy)`, `Anthropic (Expert)`, `Anthropic (Economy)`) |
| 5 | User can still override model in sidebar; tier defaults are optional, not forced |

---

## 2. Problem statement

### 2.1 Cost drivers (current)

| Driver | Location | Effect |
| --- | --- | --- |
| Premium default models | `llm_client.py` `DEFAULT_MODELS` | High $/token |
| No `max_tokens` cap | `llm_client.py` `_chat_openai`, `_chat_anthropic` | Output can exceed persona guidelines |
| 150–250 word targets | `personas.py` system prompts | ~200 words × 8 experts + ~400 moderator ≈ large output bill |
| Full transcript replay | `debate.py` `build_user_message`, `format_round_transcript` | Round 2–3 input tokens grow with prior responses |
| Anthropic `max_tokens=2048` | `llm_client.py` | Upper bound per call is high |

### 2.2 Non-goals (Phase 2a)

- Changing number of experts or rounds
- Parallel API calls
- Caching across users or persistent history
- Billing integration (optional estimate only)

---

## 3. Requirements

### 3.1 Output token controls

| ID | Requirement |
| --- | --- |
| CO-1 | Add `max_tokens` to `chat()` (or provider wrappers) with debate-appropriate defaults: **512** for experts, **768** for moderator |
| CO-2 | Tighten persona prompts: **120–180 words** for experts; moderator **≤ 350 words** |
| CO-3 | Strip trailing whitespace on completion (already partially done via `.strip()`); no change to call count |

### 3.2 Input token controls

| ID | Requirement |
| --- | --- |
| CI-1 | When building Round 2 user messages, include Round 1 transcript but **truncate each expert block** to a max character count (e.g. 800 chars per speaker) with ellipsis if truncated |
| CI-2 | Moderator prompt: same truncation rules for R1 and R2 blocks before assembly |
| CI-3 | Truncation must preserve speaker labels (`{persona_name}:\n{content}`) |
| CI-4 | Unit tests in `tests/test_debate.py` for truncation helper (no live API) |

### 3.3 Model and sidebar UX

| ID | Requirement |
| --- | --- |
| CM-1 | Replace single Provider selector with tiered provider options: `OpenAI (Expert)`, `OpenAI (Economy)`, `Anthropic (Expert)`, `Anthropic (Economy)` |
| CM-2 | Tiered defaults must map exactly: OpenAI Expert = `gpt-5.4`; OpenAI Economy = `gpt-5.4-mini`; Anthropic Expert = `claude-sonnet-4-6`; Anthropic Economy = `claude-haiku-4-5` |
| CM-3 | Selecting a tier updates the Model text input default; user override still allowed |
| CM-4 | README documents expected cost range and quality trade-offs for Expert vs Economy tiers |

### 3.4 Observability (optional but recommended)

| ID | Requirement |
| --- | --- |
| OB-1 | Log per-call approximate input/output length (chars or tokens if API returns usage) to stderr or `st.session_state` debug flag |
| OB-2 | After debate completes, show optional sidebar metric: **Estimated cost** (rough formula from usage or char heuristics) with disclaimer |

---

## 4. Implementation plan

### 4.1 Suggested changes

| Module | Change |
| --- | --- |
| `llm_client.py` | `max_tokens` param; pass to OpenAI/Anthropic; export tiered default model map (Expert/Economy per provider) |
| `personas.py` | Shorter word-band rules in system prompts |
| `debate.py` | `truncate_transcript_block(text, max_chars)`; use in `format_round_transcript` or `build_user_message` for rounds 2–3 |
| `app.py` | Provider tier selector; wire model default; optional cost estimate on complete |
| `tests/test_debate.py` | Truncation and prompt length tests |

### 4.2 Verification

1. Run identical topic twice per provider: Expert tier vs Economy tier; compare provider dashboard spend.
2. Confirm 9 API calls and 8+1 UI blocks unchanged.
3. Round 2 responses still name other experts (manual check).
4. `pytest tests/` passes.

---

## 5. Acceptance criteria

| # | Test | Pass condition |
| --- | --- | --- |
| AC-1 | Economy tier full debate | Completes with 8 transcript cards + 1 synthesis |
| AC-2 | Cost | Economy run ≤ 6¢ on same benchmark topic used during development (document topic in changelog) |
| AC-3 | Truncation | Very long Round 1 replies still allow Round 2 to complete without context overflow errors |
| AC-4 | Tier mapping | Each tier selects the required default model id (`gpt-5.4`, `gpt-5.4-mini`, `claude-sonnet-4-6`, `claude-haiku-4-5`) |
| AC-5 | Tests | `pytest` green for new helpers |

---

## 6. Deliverables checklist

| Deliverable | Required |
| --- | --- |
| `llm_client.py` max_tokens + tiered default models | Yes |
| `debate.py` transcript truncation | Yes |
| `personas.py` tighter word limits | Yes |
| `app.py` provider tier selector UI | Yes |
| `tests/test_debate.py` updates | Yes |
| `README.md` cost guidance | Yes |
| `Documentation/PHASE-CHANGELOG.md` Phase 2a entry | Yes |

---

## 7. Documentation updates (when 2a ships)

- **PHASE-CHANGELOG.md** — Phase 2a complete; benchmark topic and observed ¢/run.
- **README.md** — Expert vs Economy tiers per provider and expected cost.

**Do not update** [Phase-1a_MVP-PRD.md](Phase-1a_MVP-PRD.md) or [Phase-1b_Fix-Transcript-Rendering-PRD.md](Phase-1b_Fix-Transcript-Rendering-PRD.md).
