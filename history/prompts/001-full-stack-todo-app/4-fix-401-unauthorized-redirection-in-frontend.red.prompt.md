---
id: 4
title: Fix 401 Unauthorized Redirection in Frontend
stage: red
date: 2026-02-06
surface: agent
model: gemini-1.5-flash
feature: 001-full-stack-todo-app
branch: 001-full-stack-todo-app
user: user
command: Console Error Unauthorized: Invalid or expired token src/lib/api.ts (32:7) @ fetchApi
labels: ["bug-fix", "frontend", "authentication"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
- frontend/src/lib/api.ts
tests:
null
---

## Prompt

Console Error Unauthorized: Invalid or expired token src/lib/api.ts (32:7) @ fetchApi

## Response snapshot

Successfully modified file: E:	odo-app-phase2\frontend\src\lib\api.ts (1 replacements).

## Outcome

- ✅ Impact: The application now gracefully redirects to the login page when a 401 Unauthorized error occurs, improving user experience and session management.
- 🧪 Tests: No new tests, existing E2E tests for authentication should now pass without redirection issues.
- 📁 Files: Modified `frontend/src/lib/api.ts` to include client-side redirection for 401 errors.
- 🔁 Next prompts: Investigate backend authentication if redirection alone doesn't resolve underlying session issues.
- 🧠 Reflection: The HttpOnly cookie strategy requires client-side handling of 401s via redirection, as the client cannot directly manipulate the token.

## Evaluation notes (flywheel)

- Failure modes observed: Application failing to handle 401 Unauthorized error gracefully, leading to a broken user experience.
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): N/A
