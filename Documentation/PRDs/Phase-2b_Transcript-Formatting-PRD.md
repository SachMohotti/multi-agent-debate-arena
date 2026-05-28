# PRD: Phase 2b — Transcript and Synthesis Formatting

## 1. Overview

### 1.1 Status

| Field | Value |
| --- | --- |
| **Phase** | 2b |
| **Type** | Optimisation / UX polish |
| **Implementation** | Not started |
| **Depends on** | [Phase 1a](Phase-1a_MVP-PRD.md), [Phase 1b](Phase-1b_Fix-Transcript-Rendering-PRD.md) (shipped) |
| **Recommended order** | After or parallel with [Phase 2a](Phase-2a_Cost-Optimisation-PRD.md) |

### 1.2 Summary

Expert and moderator responses often include **excessive blank lines** (e.g. between bullet points in lists). The UI renders content as **HTML-escaped plain text** with `white-space: pre-wrap`, so every newline from the model is visible. Phase 2b normalises content for display and renders **markdown** so lists and headings read cleanly.

### 1.3 Relationship to Phase 2a

| Area | 2a | 2b |
| --- | --- | --- |
| Primary goal | Lower API cost | Readable transcript cards |
| Shared hook | Optional: reuse `normalize_message_content()` when building transcripts (minor input-token savings) | Required for display |

### 1.4 Success criteria

| # | Criterion |
| --- | --- |
| 1 | Bullet lists in transcript cards have **at most one** blank line between items |
| 2 | Markdown headings and bullets render correctly (not shown as literal `##` or `-` with huge gaps) |
| 3 | Persona color accent and round label unchanged |
| 4 | No XSS: user topic and model output remain safe in the UI |

---

## 2. Problem statement

### 2.1 Observed behavior

- LLM output contains `\n\n\n` between list items.
- `render_message_card` in `app.py` uses `html.escape(body)` inside a `<div style="white-space: pre-wrap;">`, so markdown syntax is not interpreted and vertical spacing is exaggerated.

### 2.2 Expected behavior

- Collapse runs of **3+** newlines to **2** before render (paragraph break preserved).
- Render message body via Streamlit markdown (or a safe markdown pipeline) inside the card chrome.
- Synthesis panel uses the same normalisation (prep for [Phase 3a](Phase-3a_Synthesis-Export-PRD.md) export consistency).

---

## 3. Requirements

### 3.1 Content normalisation

| ID | Requirement |
| --- | --- |
| FN-1 | Add `normalize_message_content(text: str) -> str` in a small module (e.g. `formatting.py` or `debate.py`) |
| FN-2 | Rules: strip leading/trailing whitespace; replace `\n{3,}` with `\n\n`; optionally trim trailing spaces per line |
| FN-3 | Apply normalization when storing completed messages in session state (after each API call) **or** only at render time (document choice; prefer at store time for consistent export later) |
| FN-4 | Unit tests for normalisation edge cases (empty string, only newlines, code blocks if present) |

### 3.2 Transcript card rendering

| ID | Requirement |
| --- | --- |
| UI-1 | Replace escaped pre-wrap body with `st.markdown` for content inside card layout, OR use Streamlit container + markdown while keeping left border via custom CSS/markdown container |
| UI-2 | Header line remains: `{persona_name} · Round {n}` with persona color |
| UI-3 | Long unbroken strings wrap without breaking layout |

### 3.3 Synthesis panel

| ID | Requirement |
| --- | --- |
| SY-1 | Apply same `normalize_message_content` to synthesis before display |
| SY-2 | Render synthesis as markdown (moderator already uses `##` headings in prompt) |

### 3.4 Prompt nudge (optional)

| ID | Requirement |
| --- | --- |
| PR-1 | Add one line to expert/moderator rules: “Use compact markdown lists without blank lines between items.” |

---

## 4. Implementation plan

### 4.1 Suggested changes

| Module | Change |
| --- | --- |
| `formatting.py` (new) or `debate.py` | `normalize_message_content` |
| `app.py` | Update `render_message_card`, `render_synthesis_panel` |
| `personas.py` | Optional compact-list rule |
| `tests/test_debate.py` or `tests/test_formatting.py` | Normalisation tests |

### 4.2 Out of scope

- Full CommonMark compliance audit
- Syntax highlighting for code fences
- PDF export

---

## 5. Acceptance criteria

| # | Test | Pass condition |
| --- | --- | --- |
| AC-1 | List-heavy expert reply | No large gaps between bullets |
| AC-2 | Moderator synthesis | `## Summary` renders as heading |
| AC-3 | Security | Script tags in model output do not execute (Streamlit default escaping) |
| AC-4 | Regression | 8 cards + 1 synthesis after full debate |
| AC-5 | Tests | Normalisation unit tests pass |

---

## 6. Deliverables checklist

| Deliverable | Required |
| --- | --- |
| `normalize_message_content` helper | Yes |
| `app.py` card + synthesis rendering | Yes |
| Tests | Yes |
| `README.md` note on markdown rendering | Optional |
| `Documentation/PHASE-CHANGELOG.md` Phase 2b entry | Yes |

---

## 7. Documentation updates (when 2b ships)

- **PHASE-CHANGELOG.md** — Phase 2b complete.
- **README.md** — Transcript renders markdown.

**Do not update** historical Phase 1 PRDs.
