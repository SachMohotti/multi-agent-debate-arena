# PRD: Phase 3b — Configurable Expert Roster

## 1. Overview

### 1.1 Status

| Field | Value |
| --- | --- |
| **Phase** | 3b |
| **Type** | Feature |
| **Implementation** | Not started |
| **Depends on** | Phase 1 complete; [Phase 3a](Phase-3a_Synthesis-Export-PRD.md) independent |
| **Blocks** | [Phase 3c](Phase-3c_Custom-Agents-PRD.md) |

### 1.2 Summary

Today four experts always participate in Rounds 1–2 (`EXPERTS` tuple, `DEBATE_CALL_COUNT = 9`). Phase 3b lets the user **select which built-in experts** join the debate before starting. The orchestrator computes call count dynamically; the moderator prompt lists only selected experts.

### 1.3 Success criteria

| # | Criterion |
| --- | --- |
| 1 | User selects 2–4 experts via sidebar (minimum 2 for meaningful debate) |
| 2 | API call count = `(selected_count × 2) + 1` moderator |
| 3 | UI shows one card per expert per round; synthesis references only selected roles |
| 4 | Default selection = all four (backward-compatible behavior) |

---

## 2. Requirements

### 2.1 Selection UI

| ID | Requirement |
| --- | --- |
| SE-1 | Sidebar **Experts** section: multiselect or checkboxes for the four Phase 1a personas by display name |
| SE-2 | Validation: at least **2** experts selected before **Start debate** |
| SE-3 | Persist selection in `st.session_state` for the session |
| SE-4 | Disable changing selection while `debate_status == "running"` |

### 2.2 Orchestration

| ID | Requirement |
| --- | --- |
| OR-1 | Replace fixed `DEBATE_CALL_COUNT = 9` with `debate_call_count(selected_experts) -> int` |
| OR-2 | Replace `step_persona_and_round(step)` to iterate selected experts in stable order (same order as `EXPERTS` tuple, filtered) |
| OR-3 | Round 1: each selected expert once; Round 2: same order; Round 3: moderator |
| OR-4 | `advance_debate_step` accepts `experts: tuple[Persona, ...]` |
| OR-5 | `format_round_transcript` unchanged in shape; only messages from selected experts exist |
| OR-6 | Moderator system prompt: interpolate list of selected expert names (template or dynamic append) |

### 2.3 Incremental UI (Phase 1b pattern)

| ID | Requirement |
| --- | --- |
| UI-1 | Keep one `st.rerun()` per API call |
| UI-2 | `debate_step` runs `0 .. call_count - 1` |
| UI-3 | Status **Complete** when step reaches call count |

### 2.4 Session state

| ID | Requirement |
| --- | --- |
| ST-1 | New key: `selected_expert_ids: list[str]` |
| ST-2 | On start debate, snapshot selection into debate run config (topic, provider, experts) |

---

## 3. Implementation plan

### 3.1 Module changes

| Module | Change |
| --- | --- |
| `debate.py` | Dynamic step mapping, `debate_call_count`, expert list param through `advance_debate_step` / `run_debate` |
| `personas.py` | `MODERATOR` prompt template with `{expert_names}` or builder function `moderator_prompt(experts)` |
| `app.py` | Multiselect UI, validation, pass experts into advance loop |
| `tests/test_debate.py` | Step index tests for 2, 3, 4 expert configurations |

### 3.2 Call count reference

| Experts | R1 | R2 | Mod | Total calls |
| --- | --- | --- | --- | --- |
| 4 | 4 | 4 | 1 | 9 |
| 3 | 3 | 3 | 1 | 7 |
| 2 | 2 | 2 | 1 | 5 |

---

## 4. Acceptance criteria

| # | Test | Pass condition |
| --- | --- | --- |
| AC-1 | All four selected | Identical behavior to Phase 1 (9 calls, 8 cards) |
| AC-2 | Two experts only | 5 API calls, 4 cards + synthesis |
| AC-3 | One expert selected | Start blocked with error |
| AC-4 | Round 2 | Responses reference only selected peers |
| AC-5 | Moderator | Synthesis mentions only selected experts |
| AC-6 | Tests | Dynamic step tests pass |

---

## 5. Non-goals

- User-defined custom personas ([Phase 3c](Phase-3c_Custom-Agents-PRD.md))
- Per-expert model selection
- Skipping Round 2

---

## 6. Deliverables checklist

| Deliverable | Required |
| --- | --- |
| `debate.py` dynamic orchestration | Yes |
| `personas.py` moderator template | Yes |
| `app.py` expert multiselect | Yes |
| `tests/test_debate.py` | Yes |
| `README.md` configurable experts | Yes |
| `Documentation/PHASE-CHANGELOG.md` Phase 3b entry | Yes |

---

## 7. Documentation updates (when 3b ships)

- **PHASE-CHANGELOG.md** — Phase 3b complete; call count formula.
- **README.md** — Expert selection in sidebar.

**Do not update** [Phase-1a_MVP-PRD.md](Phase-1a_MVP-PRD.md).
