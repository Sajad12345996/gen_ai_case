---
name: docs-sync
description: Audit the codebase and root Markdown docs, then update only the documentation that is out of sync.
agent: documentation-editor
argument-hint: "Describe the recent code change or target docs to audit"
---

Review the current implementation in [backend/main.py](../../backend/main.py) and [frontend/app.py](../../frontend/app.py), then compare it against the root documentation:

- [README.md](../../README.md)
- [ARCHITECTURE.md](../../ARCHITECTURE.md)
- [BUSINESS_CASE.md](../../BUSINESS_CASE.md)
- [PROJECT_SUMMARY.md](../../PROJECT_SUMMARY.md)
- [SUBMISSION_CHECKLIST.md](../../SUBMISSION_CHECKLIST.md)

Task:

1. Identify only the statements that are no longer accurate.
2. Update the minimum number of files needed.
3. Keep wording precise and defensible.
4. Preserve the project’s case-study tone.
5. Summarize what drift was fixed.

User context:

${input:changeSummary:What changed in the code or what docs should be checked?}