# Code Review Summary — EPMCDMETST-79563 (Draft, awaiting human approval)

## Overview & scope
Reviewed PR **#3** implementing blog post comments (create/list/delete) for Flaskr against the provided requirement IDs **FR-001..FR-009** and **NFR-001..NFR-002**.

**Pull request:** https://github.com/vaishali-qa-automation/flaskr/pull/3  
**Base:** `master` @ `8a48e0ed86333fc6b13033724681d83af9de705d`  
**Reviewed branch:** `flaskr_enhancement_EPMCDMETST-79563` up to `077044ffa4702a71d4356a3bed6761a31ea852d0`

## Inputs reviewed
- Requirements list provided in the review request (FR-001..FR-009, NFR-001..NFR-002)
- PR diff for #3
- GitHub Actions checks on the PR head SHA

> Note: `design.md`, `requirements.md`, and `dev-summary.md` files were not present in the PR diff; review performed against the requirement list included in the request.

## Checks run / observed
- **CI:** Observed GitHub Actions check `build-test` **success** (pytest + python build + artifact uploads).  
  See PR checks: `build-test` (2 successful runs).

## Findings summary
| Severity | Category | Count |
|---|---:|---:|
| Blocking | Database | 1 |
| Non-blocking | Maintainability | 1 |
| Non-blocking | UX | 1 |
| Non-blocking | Correctness | 1 |
| Praise | Tests | 1 |

## Review comments (as posted on the PR)
| File | Line | Severity | Category | Related requirement | Status |
|---|---:|---|---|---|---|
| `flaskr/schema.sql` | 13 | BLOCKING | Database | FR-009 | Open |
| `flaskr/templates/show_entry.html` | 24 | NON-BLOCKING | Maintainability | FR-002 | Open |
| `flaskr/templates/show_entry.html` | 29 | NON-BLOCKING | UX | FR-005 | Open |
| `flaskr/flaskr.py` | 153 | NON-BLOCKING | Correctness / Tests | NFR-001 | Open |
| `tests/test_comments.py` | 94 | PRAISE | Tests | FR-004, NFR-002 | N/A |

## Requirements conformance check
- **FR-001 (Auth user can add comment):** Implemented via `POST /entry/<id>/comments` + UI form when logged in; tested.
- **FR-002 (Validate empty and >1000):** Implemented server-side; tested. (Minor drift risk due to duplicated constant in template.)
- **FR-003 (Show comments on post view):** Implemented via `/entry/<id>`; tested.
- **FR-004 (Oldest-first + author/timestamp):** Implemented `ORDER BY created_at, id`; displayed; tested.
- **FR-005 (Anonymous gating + login link):** Implemented; tested. (UX improvement suggested: preserve return URL.)
- **FR-006 (Anonymous POST behavior):** Implemented as `401` via `abort(401)`; tested.
- **FR-007 (Author-only delete):** Implemented server-side `author == session.username`; tested.
- **FR-008 (Delete semantics):** Implemented as hard delete; tested.
- **FR-009 (Persist comment model/schema):** Comments table created; **blocking note**: FK enforcement/cascade not guaranteed in SQLite without PRAGMA and/or explicit ON DELETE.
- **NFR-001 (Server-side authz):** Implemented with 401/403 checks; minor robustness note about session username source.
- **NFR-002 (Automated tests):** Added `tests/test_comments.py` with broad coverage.

## Review iterations
- Iteration 1: Review of PR head `077044ffa4702a71d4356a3bed6761a31ea852d0`.

## Verdict
**Changes requested** — due to the blocking database integrity item (FK enforcement / orphan risk) in `schema.sql`.

## Open questions / unresolved items
- None raised beyond the specific findings above.

## Link to PR review
See PR #3 review comments: https://github.com/vaishali-qa-automation/flaskr/pull/3
