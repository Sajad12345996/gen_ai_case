---
name: demo-validation
description: Validate that the project can be installed and run from the README, then report mismatches or failures. Use when checking demo readiness or README accuracy.
argument-hint: "Optional focus, such as backend startup, frontend startup, or full README validation"
---

# Demo validation skill

Use this skill when the user asks whether the project works, whether the README is accurate, or whether the app is ready for a demo.

## Workflow

1. Read [README.md](../../../README.md), [requirements.txt](../../../requirements.txt), [backend/main.py](../../../backend/main.py), [frontend/app.py](../../../frontend/app.py), and [backend/.env.example](../../../backend/.env.example).
2. Compare the documented steps to the actual repository structure and runtime assumptions.
3. If the environment is available, run the documented setup and startup steps in the safest sensible order.
4. Check for obvious mismatches such as missing files, wrong commands, invalid dependency references, or outdated API response documentation.
5. Summarize:
   - what worked
   - what failed
   - what the README should say instead

## Repository-specific reminders

- Dependencies are installed from the root [requirements.txt](../../../requirements.txt).
- The backend needs `backend/.env` with `GEMINI_API_KEY`.
- Backend start command: `python -m uvicorn backend.main:app --reload`
- Frontend start command: `streamlit run frontend/app.py`
- The root endpoint of the backend is not defined, so `GET /` returning 404 is expected.

## Output format

Return a concise validation summary with:

1. readiness status
2. confirmed working steps
3. documentation mismatches
4. recommended fixes