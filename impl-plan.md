# Implementation Plan — EPMCDMETST-79563 — Flaskr Comments on Posts

**Status:** Draft, awaiting human approval  
**Repo:** https://github.com/org/flaskr  
**Base branch:** `main`  
**Primary Jira story:** EPMCDMETST-79563  
**Related Jira items:** EPMCDMETST-80016, EPMCDMETST-80017, EPMCDMETST-80019, EPMCDMETST-80020, EPMCDMETST-80021, EPMCDMETST-80022, EPMCDMETST-80023, EPMCDMETST-80014, EPMCDMETST-81383, EPMCDMETST-81384  
**Requirements covered:** FR-1 … FR-12 (see traceability)

---

## 1) Overview & Scope

Implement a **comments feature** on Flaskr post detail pages:

- Authenticated users can create comments (FR-1).
- Persist comment with post_id, author_id, created timestamp (FR-2).
- Display comments oldest-first with author + timestamp (FR-3, FR-4).
- Anonymous users: no comment form; show “Log in to comment” link (FR-5).
- Validation: non-empty; max length 1000 (FR-7, FR-8; NFR-1).
- Comment deletion: author-only; deleted comments not shown (FR-9, FR-10; NFR-2).
- Update docs and automated tests (FR-11).
- Potentially include post edit/delete enhancements if truly in scope (FR-12).

**Out of scope:** comment editing, admin/moderation deletion, threaded comments, reactions/attachments/rich text.

---

## 2) Implementation Approach & Order

### Proposed delivery order (with rationale)

1. **Confirm blocking decisions** (delete semantics; anonymous POST behavior).  
   *Rationale:* these directly affect routes, status codes/redirects, DB schema, and acceptance tests.

2. **Data model + migration/init updates** for Comments.  
   *Rationale:* required before backend handlers and tests.

3. **Backend comment create + list retrieval** (including validation + auth).  
   *Rationale:* provides core functionality and API surface for UI/tests.

4. **Backend comment deletion (author-only)** and any soft/hard delete behavior.  
   *Rationale:* required for permissions requirements and UI delete controls.

5. **UI updates** (post detail page comment list, form, “log in to comment” link, delete button visibility, flash messages).  
   *Rationale:* user-facing acceptance criteria depend on it.

6. **Test suite updates** (unit/integration).  
   *Rationale:* verifies requirements and prevents regression.

7. **Docs updates** (README/usage + migration notes + link to Confluence FRD).  
   *Rationale:* completes FR-11 and supports future maintenance.

### Parallelization

- UI work can start after backend route shapes and template contract are agreed, but will be smoother once backend create/list endpoints are in place.
- Docs can be drafted early but finalized after decisions (FR-6, FR-10) are resolved.
- Post edit/delete enhancements (FR-12) can be done in parallel *if confirmed in scope*, but may impact templates and tests.

---

## 3) Task Breakdown (small, verifiable units)

> Estimates are relative (S/M/L) and assume a single developer familiar with Flaskr.

| Task ID | Description (verifiable outcome) | Phase | Requirement IDs | Jira key | Dependencies | Est. |
|---|---|---|---|---|---|---|
| T1 | Confirm decisions for (a) comment delete semantics (hard vs soft) and (b) unauth comment POST behavior; record outcomes in plan notes and align tests accordingly | Analysis/Prep | FR-6, FR-10 | EPMCDMETST-80016, EPMCDMETST-80017 | — | S |
| T2 | Repo reconnaissance: locate current post detail route/template, auth helpers, DB layer/migration pattern; document discovered file paths for implementation | Analysis/Prep | FR-1..FR-5, FR-7..FR-9, FR-12 | EPMCDMETST-79563 | — | S |
| T3 | Design dependency checkpoint: decide comment table schema fields and constraints (length, created, foreign keys, optional deleted flag) consistent with decision from T1 | Design dependency | FR-2, FR-7, FR-8, FR-10 | EPMCDMETST-80016 | T1, T2 | S |
| T4 | Implement DB schema changes for comments (new table and indices); ensure local init/migration path works in Flaskr | Dev (DB) | FR-2, FR-10, NFR-1 | EPMCDMETST-80020 | T3 | M |
| T5 | Implement backend: create comment handler/route with server-side auth enforcement; validate non-empty and <=1000; behavior for unauth POST per T1 | Dev (Backend) | FR-1, FR-6, FR-7, FR-8, NFR-2 | EPMCDMETST-80020 | T4 | M |
| T6 | Implement backend: fetch comments for post detail view ordered oldest-first; include author + timestamp in query result | Dev (Backend) | FR-3, FR-4 | EPMCDMETST-80020 | T4 | S |
| T7 | Implement backend: delete comment endpoint/handler; enforce author-only; deletion semantics per T1; ensure deleted comments not returned/shown | Dev (Backend) | FR-9, FR-10, NFR-2 | EPMCDMETST-81383 (or 81384) | T1, T4 | M |
| T8 | Update templates/UI: post detail page shows comment list oldest-first with author+timestamp; show form only if logged in; show “Log in to comment” link otherwise | Dev (UI) | FR-3, FR-4, FR-5 | EPMCDMETST-80021 | T5, T6 | M |
| T9 | Update templates/UI: comment submission form posts to backend; show validation errors/flash messages; preserve user input on error as applicable | Dev (UI) | FR-1, FR-7, FR-8 | EPMCDMETST-80021 | T5, T8 | S |
| T10 | Update templates/UI: show delete action/button only to comment author; wire to delete endpoint; confirm post-delete UX (redirect/flash) | Dev (UI) | FR-9, FR-10 | EPMCDMETST-80021 | T7, T8 | S |
| T11 | If confirmed in scope: implement/verify post edit/delete enhancements (backend + permissions) and template links consistent with Flaskr patterns | Dev (Backend/UI) | FR-12 | EPMCDMETST-80019 | T2 | M (or 0 if de-scoped) |
| T12 | Add/extend automated tests for: comment create (auth), anonymous restrictions (UI + POST), validations, ordering, author+timestamp presence | Test | FR-1..FR-8 | EPMCDMETST-80022 | T4, T5, T6, T8, T9 | M |
| T13 | Add/extend automated tests for: delete authorization (author vs non-author), deletion semantics (hard/soft), deleted comments not shown | Test | FR-9, FR-10 | EPMCDMETST-80022 | T7, T10 | M |
| T14 | Regression tests: ensure existing post listing/detail flows still work; ensure auth/login/register tests unaffected; verify no template breakage | Test | FR-1..FR-12 (regression) | EPMCDMETST-80022 | T8–T10 (and T11 if used) | S |
| T15 | Docs: update README/usage notes: how to comment, validation rules, permissions, and any DB init/migration steps; link to canonical Confluence FRD | Docs | FR-11 | EPMCDMETST-80014 / EPMCDMETST-80023 | T1, T4 | S |
| T16 | Cleanup/coordination: resolve duplicates (81383 vs 81384, 80014 vs 80023) by deciding canonical owners/scope and updating Jira (no writes in this step) | Project hygiene | (supports all) | EPMCDMETST-79563 | T1 | S |

---

## 4) Dependencies Summary

- **T1 blocks**: T3, T5, T7, T12, T13, T15 (because redirect/status codes and delete semantics affect implementation + tests + docs).
- **T4 blocks**: T5–T7, T12–T13 (no DB, no persistence).
- **T5+T6 block**: T8–T9 (UI needs backend contract).
- **T7 blocks**: T10 and T13 (delete UI + tests).
- **T11 is conditional** on scope confirmation (Open Question #5).

Parallel candidates after T4:
- T6 can be developed in parallel with T5.
- T15 can be drafted once T1 is decided, while development continues.
- Test tasks T12/T13 can begin as soon as relevant backend endpoints exist, before UI polish.

---

## 5) Test & Quality Approach

### Acceptance criteria to convert into Gherkin scenarios
- **FR-1**: authenticated comment creation appears under post
- **FR-3**: comments ordered oldest-first
- **FR-5**: anonymous sees no form and sees “Log in to comment”
- **FR-6**: anonymous POST behavior matches decision (redirect vs 401/403)
- **FR-7**: empty comment rejected, not saved
- **FR-8**: >1000 rejected, not saved
- **FR-9**: author can delete, non-author cannot
- **FR-10**: deletion semantics + deleted comments not shown
- **FR-12** (if in scope): post edit/delete author-only

### Automated test types
- **Unit tests**: validation helpers (non-empty trimming; length boundary); authorization helpers for comment delete.
- **Integration tests (Flask test client)**:
  - Create comment: logged-in vs logged-out
  - Validation errors and persistence checks
  - Ordering checks via multiple inserts with controlled timestamps (or inserted order if timestamps are set deterministically)
  - Delete comment authorization and behavior
  - Regression for existing post CRUD/login/register flows

### Regression coverage (minimum)
- Post create/view still works.
- Login/logout still works.
- Existing templates render without errors.
- No new route breaks existing navigation.

---

## 6) Definition of Done (DoD)

### Per task (general)
A task is done when:
- Code compiles/runs locally.
- Relevant unit/integration tests added/updated and passing.
- Requirement IDs referenced by the task are demonstrably satisfied (via tests or manual verification steps).
- No new lint/test failures introduced.

### Per story (EPMCDMETST-79563)
Story is done when:
- All applicable requirements FR-1 through FR-11 (and FR-12 if in scope) are implemented.
- Decision tickets (80016, 80017) are resolved and reflected in behavior/tests/docs.
- UI matches requirements (comment list, form visibility, login link, delete control visibility).
- Tests cover create, display, validation, authz, delete, plus regression.
- Docs updated and reference the canonical FRD.

---

## 7) Risks, Assumptions & Estimates

### Risks & mitigations
- **R1: Decisions not made (80016/80017)** → Mitigation: treat T1 as a blocker; implement behind a single clear behavior only after decision; avoid dual-behavior code paths.
- **R2: Duplicate Jira tasks (81383/81384, 80014/80023)** → Mitigation: resolve canonical task ownership early (T16) to avoid duplicate work.
- **R3: Schema/migration mismatch with current Flaskr setup** → Mitigation: do T2 reconnaissance; implement schema changes following existing patterns; add a smoke test that initializes DB and performs CRUD.
- **R4: Fragile ordering tests due to timestamps** → Mitigation: insert comments with deterministic timestamps or sort by (created, id) consistently.

### Assumptions & constraints
- Flaskr has an existing user/auth model and post detail page.
- DB initialization/migration method exists or can be extended (e.g., schema.sql or migration mechanism).
- Constraint: comment max length is 1000 (NFR-1).
- Server-side authz must be enforced (NFR-2).

### Estimates (overall)
- Comments feature (DB + backend + UI + tests + docs): **M–L** depending on existing codebase maturity and migration approach.
- Post edit/delete enhancements (if included): additional **M**.

---

## 8) Open Questions for the Design Phase

1. **Delete semantics (FR-10 / EPMCDMETST-80016):** hard delete vs soft delete (and if soft: use `deleted_at`, `is_deleted`, or similar).
2. **Unauthenticated comment POST (FR-6 / EPMCDMETST-80017):** redirect to login vs 401/403 (and whether to flash message).
3. **Validation error copy:** should tests assert exact strings or only presence of error state?
4. **Duplicate deletion Jira tasks:** pick canonical between EPMCDMETST-81383 and EPMCDMETST-81384.
5. **Is post edit/delete (FR-12 / EPMCDMETST-80019) truly in scope for this story?** If yes, define exact acceptance criteria for those enhancements and any UI changes required.
6. **Canonical documentation task:** define split between EPMCDMETST-80014 and EPMCDMETST-80023 (repo README vs Confluence update vs both).

---

## 9) Traceability (Requirements → Tasks)

| Requirement ID | Summary | Tasks |
|---|---|---|
| FR-1 | Create comment (auth) | T5, T8, T9, T12 |
| FR-2 | Persist comment fields | T3, T4, T5, T12 |
| FR-3 | Display ordered oldest-first | T6, T8, T12 |
| FR-4 | Show author + timestamp | T6, T8, T12 |
| FR-5 | Anonymous UI restrictions | T8, T12 |
| FR-6 | Anonymous POST behavior | T1, T5, T12, T15 |
| FR-7 | Validate non-empty | T5, T9, T12 |
| FR-8 | Validate max length 1000 | T5, T9, T12 |
| FR-9 | Delete comment (author-only) | T7, T10, T13 |
| FR-10 | Deletion semantics; deleted not shown | T1, T3, T7, T10, T13, T15 |
| FR-11 | Documentation updates | T15 |
| FR-12 | Post edit/delete enhancements (if in scope) | T11, T14 |

---

## 10) Proposed Jira Sub-tasks (no writes; for review)

These are **proposals only**; they should be created only if they do not already exist or if existing tasks are too broad.

1. **EPMCDMETST-79563 — “Repo reconnaissance & implementation notes”** (maps to T2)  
   *Reason:* makes early discovery explicit and shareable.

2. **EPMCDMETST-80020 — “DB schema/migration for comments”** (maps to T4)  
   *Reason:* separates DB work from endpoint work for clearer verification.

3. **EPMCDMETST-80020 — “Comment list retrieval + ordering contract”** (maps to T6)  
   *Reason:* keeps ordering requirement (FR-3) visible as its own deliverable.

4. **EPMCDMETST-80021 — “Post detail template: comment list + login gating”** (maps to T8)  
   *Reason:* clarifies UI ownership and acceptance checks.

5. **EPMCDMETST-80022 — “Comment ordering/validation integration tests”** (maps to T12)  
   *Reason:* ensures test effort is tracked distinctly.

6. **EPMCDMETST-80022 — “Comment delete authorization + semantics tests”** (maps to T13)  
   *Reason:* isolates sensitive authz behavior coverage.

7. **EPMCDMETST-79563 — “Resolve duplicate tasks & confirm in-scope items”** (maps to T16)  
   *Reason:* prevents drift between 81383/81384 and 80014/80023, and clarifies FR-12 scope.

If the team prefers not to create new subtasks, map T2/T4/T6/T12/T13/T16 onto the existing subtasks listed in the requirements and track them via checklists in Jira comments instead.

---
