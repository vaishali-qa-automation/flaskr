# Implementation Plan — EPMCDMETST-79563 (Flaskr comments)

**Status:** Draft, awaiting human approval  
**Repo:** https://github.com/vaishali-qa-automation/flaskr  
**Base branch:** `master`  
**Jira (system of record):** EPMCDMETST-79563 (and listed sub-tasks)  
**Scope:** Implement blog post comments: create (auth only), validate, list/display with ordering/metadata, and delete (author-only), including DB schema and automated tests.

---

## 1) Overview & scope

This plan implements the requirements in `requirements.md` for **EPMCDMETST-79563**:

- Add comment on a post for authenticated users (FR-001)
- Validate comment body (required, max length 1000) (FR-002)
- Display comments on post detail view (FR-003)
- Enforce ordering and show author + timestamp (FR-004)
- Hide comment form for anonymous users; show login link (FR-005)
- Define and implement anonymous POST behavior (redirect vs 401/403) per decision (FR-006)
- Allow only comment author to delete their comments (FR-007)
- Implement deletion semantics (hard vs soft) per decision (FR-008)
- Persist comment model and migration (FR-009)
- Ensure server-side authorization (NFR-001)
- Add automated tests (NFR-002)

Out of scope: comment editing, threaded replies, reactions, moderation workflows.

---

## 2) Implementation approach & order (high-level)

1. **Confirm decision points** from Jira tasks:
   - Unauthenticated POST behavior (FR-006 via EPMCDMETST-80017)
   - Delete semantics (FR-008 via EPMCDMETST-80016)
2. **Add DB schema/migration** for comments (FR-009 via EPMCDMETST-81386)
3. **Backend endpoints/handlers**
   - Create comment with validation + auth (FR-001/002/006, NFR-001 via EPMCDMETST-80020)
   - Delete comment with author-only check + semantics (FR-007/008, NFR-001 via EPMCDMETST-81384)
   - Retrieve comments ordered oldest-first (FR-003/004 via EPMCDMETST-81387)
4. **UI updates** in templates/forms and conditional display (FR-003/004/005 via EPMCDMETST-80021)
5. **Automated tests** covering CRUD behaviors and authorization (NFR-002 via EPMCDMETST-80022)
6. **Regression sweep**: ensure existing post creation/view flows and auth flows remain intact.

---

## 3) Task breakdown (ordered, small, verifiable)

> Legend: Phase = Discovery/Design/DB/Backend/UI/Tests/Docs/Release  
> Estimates are relative and **only estimates** (S/M/L).

| Task ID | Description (verifiable deliverable) | Phase | Requirement IDs | Jira key | Dependencies | Estimate |
|---|---|---|---|---|---|---|
| T01 | Review existing Flaskr post detail route/template and current DB access patterns (identify where comments should hook in) | Discovery | FR-003, FR-009 | EPMCDMETST-79563 | — | S |
| T02 | Confirm decision for anonymous comment POST behavior and record it in design notes (redirect vs 401/403) | Design | FR-006 | EPMCDMETST-80017 | T01 | S |
| T03 | Confirm decision for delete semantics and record it in design notes (hard vs soft delete; fields needed) | Design | FR-008, FR-009 | EPMCDMETST-80016 | T01 | S |
| T04 | Implement DB schema for `comment` entity and migration path aligned with decision (hard/soft delete fields) | DB | FR-009, FR-008 | EPMCDMETST-81386 | T03 | M |
| T05 | Implement comment retrieval function/query for a post with ordering oldest-first (and exclude soft-deleted if applicable) | Backend | FR-003, FR-004, FR-008 | EPMCDMETST-81387 | T04, T03 | S |
| T06 | Implement backend comment-create handler/route with server-side auth enforcement | Backend | FR-001, NFR-001 | EPMCDMETST-80020 | T04, T02 | M |
| T07 | Add comment validation: non-empty/whitespace-only rejected; length <= 1000 enforced; define error feedback mechanism (flash or inline) | Backend | FR-002 | EPMCDMETST-80020 | T06 | S |
| T08 | Implement anonymous POST behavior per decision (redirect or 401/403) and ensure it is consistent across UI and tests | Backend | FR-006 | EPMCDMETST-80020 | T02, T06 | S |
| T09 | Implement backend comment-delete handler/route with author-only check; apply hard/soft semantics per decision | Backend | FR-007, FR-008, NFR-001 | EPMCDMETST-81384 | T03, T04 | M |
| T10 | Update post detail template to render comments list beneath post content and show author + timestamp | UI | FR-003, FR-004 | EPMCDMETST-80021 | T05 | S |
| T11 | Add comment submission form for logged-in users; ensure it posts to create endpoint; show validation errors | UI | FR-001, FR-002 | EPMCDMETST-80021 | T06, T07 | M |
| T12 | Anonymous gating: hide comment form and show “Log in to comment” link when not authenticated | UI | FR-005 | EPMCDMETST-80021 | T10 | S |
| T13 | Add delete control for comment author only; ensure it calls delete endpoint; show appropriate messaging | UI | FR-007, FR-008 | EPMCDMETST-80021 | T09, T10 | S |
| T14 | Tests: comment create happy-path (auth user), persisted + visible on post view | Tests | FR-001, FR-003 | EPMCDMETST-80022 | T06, T10, T11 | M |
| T15 | Tests: validation errors (empty/whitespace; >1000) and ensure not persisted | Tests | FR-002 | EPMCDMETST-80022 | T07, T11 | M |
| T16 | Tests: ordering oldest-first + metadata visible (author + timestamp present) | Tests | FR-004 | EPMCDMETST-80022 | T05, T10 | S |
| T17 | Tests: anonymous behavior — no form; login link present; anonymous POST behavior matches decision | Tests | FR-005, FR-006 | EPMCDMETST-80022 | T08, T12 | S |
| T18 | Tests: delete author-only (author can delete; other user cannot); deletion semantics verified per decision | Tests | FR-007, FR-008 | EPMCDMETST-80022 | T09, T13 | M |
| T19 | Regression tests sweep: ensure existing authentication, post create/edit/delete flows remain passing; run full test suite locally/CI | Tests | NFR-002 | EPMCDMETST-80022 | T14–T18 | S |
| T20 | Minimal documentation update if required by repo conventions (how to run migrations/tests) | Docs | NFR-002 | EPMCDMETST-79563 | T04, T19 | S |

---

## 4) Sequencing & dependencies (summary)

- **Decision tasks block DB/Backend**:
  - T02 (anonymous POST behavior) blocks T08 and informs T06 behavior for auth guard.
  - T03 (delete semantics) blocks T04 and informs T05/T09/T18.
- **DB schema blocks everything**:
  - T04 blocks backend create/delete/retrieve work (T05/T06/T09) and downstream UI/tests.
- **Backend retrieval blocks UI display**:
  - T05 → T10 (display comments).
- **Backend create blocks comment form end-to-end tests**:
  - T06/T07/T11 → T14/T15.
- **Parallelizable work**:
  - After T04 and decision points are done: UI work (T10–T13) and tests (T14–T18) can be developed in parallel, but tests depend on implemented behavior.

---

## 5) Test & quality approach

### 5.1 Acceptance criteria → Gherkin scenarios
Convert these into scenarios (at minimum):

- FR-001: Authenticated user submits a valid comment and sees it under the post.
- FR-002: Empty/whitespace comment rejected; >1000 rejected; error displayed.
- FR-004: Comments are ordered oldest-first; author + timestamp visible.
- FR-005: Anonymous user sees no comment form; sees “Log in to comment” link.
- FR-006: Anonymous POST behavior matches decision (redirect vs 401/403).
- FR-007/FR-008: Author can delete; other user cannot; deletion semantics verified.

### 5.2 Unit vs integration tests
- **Unit-ish (DB/query) tests** (if repository structure supports it):
  - Comment retrieval ordering and soft-delete filtering (T16 partial).
- **Integration tests (Flask test client)**:
  - End-to-end create/validate/display/delete flows (T14–T18).
  - Auth enforcement for create/delete (NFR-001) and anonymous UI gating (FR-005).

### 5.3 Regression coverage
- Run existing test suite.
- Add coverage to ensure post detail page still renders for:
  - posts with no comments
  - posts with many comments
- Ensure existing login/logout/register flows remain unchanged.

---

## 6) Definition of Done (DoD)

### 6.1 Per task DoD
A task is done when:
- Code changes are implemented behind existing patterns (blueprints/templates) and lint/tests pass.
- Automated test(s) exist for the behavior where appropriate (especially backend + UI behaviors).
- The change is verifiable via local run (manual check) and/or tests.

### 6.2 Story DoD (EPMCDMETST-79563)
The story is done when:
- All requirements FR-001..FR-009 and NFR-001..NFR-002 are implemented.
- Decisions in EPMCDMETST-80016 and EPMCDMETST-80017 are applied and reflected in behavior + tests.
- Comments render with author and timestamp, ordered oldest-first.
- Anonymous users cannot submit comments; behavior is consistent with decision.
- Only comment authors can delete their comments; deletion semantics match decision.
- Test suite passes and regression risks are addressed.

---

## 7) Risks & mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Decision ambiguity (redirect vs 401/403; hard vs soft delete) persists | Rework in backend, DB schema, tests | Treat T02/T03 as explicit blockers; implement behind a single well-documented behavior; keep code adaptable |
| DB migration approach unclear (Flaskr sample may not use migrations) | Could require custom migration steps; test instability | In T04, align with repo’s existing DB initialization approach; add minimal docs in T20 |
| Template changes break post detail rendering | Visible user-facing regression | Add tests for rendering post detail with/without comments; manual smoke check |
| Authorization gaps (delete or create) | Security/functional defect | Explicit server-side checks in T06/T09; negative tests in T17/T18 |

---

## 8) Assumptions & constraints

- Base branch is `master`.
- Comment max length is **1000** characters.
- Comment ordering is ascending by creation timestamp (“oldest first”).
- Existing auth system provides a user identity that can be linked to comments.
- The application has an established way to initialize/upgrade DB schema; the plan will follow it.

---

## 9) Open questions for the design phase (listed; not blocking this draft)

1. **Route contracts:** Exact routes/methods for comment create/delete and where they live (blueprint/module). (Impacts T06/T09/T11)
2. **Anonymous POST behavior (EPMCDMETST-80017):** redirect-to-login vs 401/403. (Impacts T02/T08/T17)
3. **Delete semantics (EPMCDMETST-80016):** hard vs soft delete, and required fields if soft delete. (Impacts T03/T04/T05/T09/T18)
4. **Validation error messaging:** should tests assert exact error strings or only presence/category? (Impacts T07/T15)
5. **Potential duplicate Jira sub-task:** EPMCDMETST-81383 vs EPMCDMETST-81384 both described as deletion backend tasks—confirm which is authoritative for traceability. (Impacts reporting only)
6. **Docs expectation:** whether a README update is required in addition to Confluence FRD already published. (Impacts T20)
7. **Timestamp format in UI:** exact formatting expectations (raw datetime vs formatted) and what tests should assert. (Impacts T10/T16)

---

## 10) Traceability

### 10.1 Requirements → tasks mapping

| Requirement ID | Covered by tasks |
|---|---|
| FR-001 | T06, T11, T14 |
| FR-002 | T07, T11, T15 |
| FR-003 | T05, T10, T14 |
| FR-004 | T05, T10, T16 |
| FR-005 | T12, T17 |
| FR-006 | T02, T08, T17 |
| FR-007 | T09, T13, T18 |
| FR-008 | T03, T04, T05, T09, T18 |
| FR-009 | T04, T05 |
| NFR-001 | T06, T09, T17, T18 |
| NFR-002 | T14–T19, T20 |

### 10.2 Jira → tasks mapping (plan alignment)
- **EPMCDMETST-79563**: overall delivery (T01–T20)
- **EPMCDMETST-80016**: deletion semantics decision (T03)
- **EPMCDMETST-80017**: anonymous POST decision (T02)
- **EPMCDMETST-81386**: DB schema/migration (T04)
- **EPMCDMETST-81387**: retrieval + ordering contract (T05)
- **EPMCDMETST-80020**: backend create + authz (T06–T08)
- **EPMCDMETST-81384**: backend delete + authz (T09)
- **EPMCDMETST-80021**: UI changes (T10–T13)
- **EPMCDMETST-80022**: tests (T14–T20)

---
