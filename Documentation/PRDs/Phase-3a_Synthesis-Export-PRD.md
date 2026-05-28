# PRD: Phase 3a — Synthesis Markdown Export

## 1. Overview

### 1.1 Status

| Field | Value |
| --- | --- |
| **Phase** | 3a |
| **Type** | Feature |
| **Implementation** | Not started |
| **Depends on** | Phase 1 complete; [Phase 2b](Phase-2b_Transcript-Formatting-PRD.md) recommended (consistent markdown body) |

### 1.2 Summary

After a debate completes, the user can **download the moderator synthesis** as a `.md` file for use in planning docs, tickets, or follow-up notes. Export includes topic metadata and timestamp; content matches what is shown in the synthesis panel.

### 1.3 Success criteria

| # | Criterion |
| --- | --- |
| 1 | Download button visible only when `debate_status == "complete"` and synthesis is non-empty |
| 2 | File downloads as `synthesis-{slug}-{date}.md` or similar sensible name |
| 3 | File contains topic, date, and full synthesis markdown |
| 4 | No API calls on download |

---

## 2. Requirements

### 2.1 Export content

| ID | Requirement |
| --- | --- |
| EX-1 | Markdown structure: |
| | `# Debate synthesis` |
| | `**Topic:** {topic}` |
| | `**Date:** {ISO local date or UTC}` |
| | blank line |
| | `{synthesis body}` |
| EX-2 | Body uses normalized synthesis from session state (same helper as Phase 2b if shipped) |
| EX-3 | UTF-8 encoding |

### 2.2 UI

| ID | Requirement |
| --- | --- |
| UI-1 | `st.download_button` below or beside synthesis panel label **Download synthesis (.md)** |
| UI-2 | `mime="text/markdown"` |
| UI-3 | Button disabled/hidden during `running` or `error` |
| UI-4 | Starting a new debate does not trigger download of stale synthesis (state cleared on new start) |

### 2.3 Filename

| ID | Requirement |
| --- | --- |
| FN-1 | Slugify topic: lowercase, alphanumeric + hyphens, max 40 chars |
| FN-2 | Pattern: `debate-synthesis-{slug}-{YYYYMMDD}.md` |

---

## 3. Implementation plan

| Module | Change |
| --- | --- |
| `app.py` | `build_synthesis_markdown(topic, synthesis) -> str`; download button in `render_synthesis_panel` or adjacent |
| `formatting.py` / `debate.py` | Reuse `normalize_message_content` if available |

No changes to `debate.py` orchestration or `llm_client.py`.

---

## 4. Acceptance criteria

| # | Test | Pass condition |
| --- | --- | --- |
| AC-1 | Complete debate | Button appears; click downloads valid `.md` |
| AC-2 | Open in editor | Headings and lists render when previewed |
| AC-3 | New debate | Old file name/content not offered until new run completes |
| AC-4 | Empty synthesis | No download button |

---

## 5. Deliverables checklist

| Deliverable | Required |
| --- | --- |
| `app.py` download button + builder | Yes |
| `README.md` export feature | Yes |
| `Documentation/PHASE-CHANGELOG.md` Phase 3a entry | Yes |

---

## 6. Documentation updates (when 3a ships)

- **PHASE-CHANGELOG.md** — Phase 3a complete.
- **README.md** — Synthesis export under Core Features.

---

## 7. Future extensions (out of scope)

- Export full transcript (all rounds)
- Export to PDF
- Auto-save to disk without user click
