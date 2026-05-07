---
name: doc-consistency
description: Audit code and documentation for drift, then update inaccurate Markdown files. Use after backend, frontend, API, or architecture changes.
argument-hint: "Optional scope, such as README only, architecture docs, or all root docs"
---

# Documentation consistency skill

Use this skill after code changes or when the user asks whether the documentation still matches the implementation.

## Workflow

1. Inspect the current implementation in [backend/main.py](../../../backend/main.py) and [frontend/app.py](../../../frontend/app.py).
2. Compare it against the root documentation:
   - [README.md](../../../README.md)
   - [ARCHITECTURE.md](../../../ARCHITECTURE.md)
   - [BUSINESS_CASE.md](../../../BUSINESS_CASE.md)
   - [PROJECT_SUMMARY.md](../../../PROJECT_SUMMARY.md)
   - [SUBMISSION_CHECKLIST.md](../../../SUBMISSION_CHECKLIST.md)
3. Find inaccurate statements about:
   - repo structure
   - setup commands
   - backend request flow
   - API response shape
   - frontend behavior
   - security/readiness claims
4. Update only the files that need changes.
5. Summarize what was corrected.

## Repository-specific checks

- Confirm docs refer to the root [requirements.txt](../../../requirements.txt).
- Confirm backend docs mention routing, structured results, and grounded answer synthesis where relevant.
- Confirm claims about execution safety and readiness are accurate for an MVP.
- Confirm business and summary docs do not overstate “production-ready” capabilities.