# PRD: Phase 3c — Custom Agent Definitions

## 1. Overview

### 1.1 Status

| Field | Value |
| --- | --- |
| **Phase** | 3c |
| **Type** | Feature |
| **Implementation** | Not started |
| **Depends on** | [Phase 3b](Phase-3b_Configurable-Agents-PRD.md) (dynamic roster and orchestration) |

### 1.2 Summary

Users can **define additional expert personas** (name, short title, system prompt, accent color) and include them in the debate roster alongside built-in experts. Agent metadata is abstracted into a persistent **Agent Directory** file, and custom agents are written to that file at creation time.

### 1.3 Success criteria

| # | Criterion |
| --- | --- |
| 1 | User can add, edit, and remove custom agents from the sidebar |
| 2 | Custom agents appear in the expert multiselect from Phase 3b |
| 3 | Custom agents participate in Rounds 1–2 with the same orchestration rules |
| 4 | Built-in four experts remain available and unchanged by default |
| 5 | Invalid prompts (empty name or system prompt) blocked with clear errors |
| 6 | Custom agents persist across app restarts via Agent Directory file |

---

## 2. Requirements

### 2.1 Data model

| ID | Requirement |
| --- | --- |
| DM-1 | `Persona` remains the canonical type (`id`, `name`, `title`, `rounds`, `system_prompt`, `color`) |
| DM-2 | Create an **Agent Directory** file as the source of truth for agent definitions (built-in + custom metadata) |
| DM-3 | Agent Directory uses a JSON schema with at minimum: `id`, `name`, `title`, `system_prompt`, `color`, `rounds`, `is_builtin`, `is_custom` |
| DM-4 | Custom experts are loaded from Agent Directory into `st.session_state` at app start for UI state, not as the primary persistence layer |
| DM-5 | `id` for custom agents: `custom_{slug}` or UUID; unique within Agent Directory |
| DM-6 | `rounds=(1, 2)` for all custom debate agents |

### 2.2 Agent Directory persistence

| ID | Requirement |
| --- | --- |
| AD-1 | Add a dedicated Agent Directory file path (for example `data/agent_directory.json`) and create it automatically if missing |
| AD-2 | On startup, load and validate Agent Directory; if file is invalid JSON, surface a clear error and block custom-agent CRUD until fixed |
| AD-3 | **Add agent** writes new custom agent record to Agent Directory immediately after validation |
| AD-4 | **Edit agent** updates corresponding Agent Directory record by `id` |
| AD-5 | **Delete agent** removes corresponding custom record by `id`; built-in records are protected from deletion |
| AD-6 | File writes are atomic (write temp + rename) to reduce corruption risk |
| AD-7 | Enforce deterministic ordering in file (built-ins first, then custom by name or created time) to keep diffs reviewable |
| AD-8 | Store optional metadata fields for auditability: `created_at`, `updated_at` |

### 2.3 CRUD UI

| ID | Requirement |
| --- | --- |
| CR-1 | Sidebar expander **Custom agents** with form: Name, Title (short), System prompt (textarea), Color (hex or preset picker) |
| CR-2 | **Add agent** appends to Agent Directory and in-memory list; **Edit** and **Delete** persist to Agent Directory |
| CR-3 | Max **3** custom agents in Agent Directory (prevent prompt bloat and cost explosion) |
| CR-4 | System prompt min length 100 chars; max 4000 chars |
| CR-5 | Name max 80 chars |
| CR-6 | Built-in agents are read-only in UI (cannot edit/delete from custom CRUD controls) |

### 2.4 Roster integration

| ID | Requirement |
| --- | --- |
| RO-1 | `get_all_experts() -> tuple[Persona, ...]` returns built-ins + custom |
| RO-2 | Multiselect (3b) lists built-in and custom with visual distinction (e.g. “(custom)”) |
| RO-3 | Max **5** total experts selected per debate (built-in + custom) |
| RO-4 | Moderator prompt lists all **selected** names including custom |

### 2.5 Safety and quality

| ID | Requirement |
| --- | --- |
| SA-1 | Do not execute code from prompts; store as strings only |
| SA-2 | Optional: append standard debate rules block to every custom system prompt (same Rules section as built-ins) |
| SA-3 | Color must be valid hex for UI border |
| SA-4 | Reject duplicate custom names case-insensitively unless explicitly edited on same `id` |
| SA-5 | Validate Agent Directory schema before saving and loading |

---

## 3. Implementation plan

| Module | Change |
| --- | --- |
| `agent_directory.py` (new) | `load_agent_directory()`, `save_agent_directory()`, schema validation, atomic file writes |
| `personas.py` | `BUILTIN_EXPERTS`, `persona_from_record(dict)`, `get_all_experts(records)`, debate rules constant |
| `app.py` | Custom agent CRUD UI, load/save via Agent Directory, wire into multiselect |
| `debate.py` | No structural change if 3b accepts `Persona` tuple |
| `tests/test_agent_directory.py` | Load/save/schema validation and corruption handling |
| `tests/test_personas.py` or `tests/test_debate.py` | Persona conversion + id uniqueness checks |

---

## 4. Acceptance criteria

| # | Test | Pass condition |
| --- | --- | --- |
| AC-1 | Add custom agent | Appears in multiselect; can run debate with it selected |
| AC-2 | Restart app after adding | Custom agent still present (loaded from Agent Directory) |
| AC-3 | Edit custom agent | Updated prompt persists after restart |
| AC-4 | Delete custom agent | Removed from roster and Agent Directory |
| AC-5 | Corrupt Agent Directory JSON | App shows actionable error; built-ins still usable |
| AC-6 | Max custom agents | Cannot add 4th custom |
| AC-7 | Max selected | Cannot select more than 5 experts total |
| AC-8 | Built-in only debate | Still works with zero custom agents |

---

## 5. Non-goals

- Import/export persona library JSON
- Sharing personas across users
- Moderator as custom role
- LLM-assisted prompt generation
- Cloud sync for Agent Directory

---

## 6. Deliverables checklist

| Deliverable | Required |
| --- | --- |
| `agent_directory.py` file persistence layer | Yes |
| Agent Directory file path + initial bootstrap file | Yes |
| `personas.py` custom persona helpers | Yes |
| `app.py` CRUD UI with persistent writes | Yes |
| Integration with 3b multiselect | Yes |
| Tests for validation + file persistence | Yes |
| `README.md` custom agents section | Yes |
| `Documentation/PHASE-CHANGELOG.md` Phase 3c entry | Yes |

---

## 7. Documentation updates (when 3c ships)

- **PHASE-CHANGELOG.md** — Phase 3c complete; limits documented.
- **README.md** — How to add custom agents and where Agent Directory is stored.

---

## 8. Cost note

More selected experts linearly increases API calls (`2n + 1`). Document in README; aligns with [Phase 2a](Phase-2a_Cost-Optimisation-PRD.md) economy guidance.
