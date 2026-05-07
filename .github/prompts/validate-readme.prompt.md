---
name: validate-readme
description: Check whether the README setup and run instructions match the actual repository.
agent: solution-architect
argument-hint: "Optionally add what part of the README to validate"
---

Validate the setup, installation, run, and troubleshooting guidance in [README.md](../../README.md) against the actual repository layout and code.

Always check at least:

- [requirements.txt](../../requirements.txt)
- [backend/main.py](../../backend/main.py)
- [frontend/app.py](../../frontend/app.py)
- [backend/.env.example](../../backend/.env.example)

Task:

1. Find inaccurate or outdated README statements.
2. Confirm the real commands and prerequisites.
3. Update the README if needed.
4. Summarize whether the README is accurate after the changes.

Optional focus:

${input:focusArea:Specific section or concern, e.g. installation, API response format, startup steps}