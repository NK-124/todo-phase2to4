---
id: 7
title: Fix Backend Authentication to Read Access Token from Cookie
stage: red
date: 2026-02-06
surface: agent
model: gemini-1.5-flash
feature: 001-full-stack-todo-app
branch: 001-full-stack-todo-app
user: user
command: The user provided backend logs indicating a 401 Unauthorized error even after the frontend URL was corrected. This suggested a backend authentication issue related to cookie parsing.
labels: ["bug-fix", "backend", "authentication", "cookie-management"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
- backend/src/auth.py
tests:
null
---

## Prompt

The user provided backend logs indicating a 401 Unauthorized error even after the frontend URL was corrected. This suggested a backend authentication issue related to cookie parsing.

## Response snapshot

Successfully modified file: E:	odo-app-phase2\backend\src\auth.py (1 replacements).

## Outcome

- ✅ Impact: Modified `backend/src/auth.py` to correctly extract the access token from the `HttpOnly` cookie, resolving the `401 Unauthorized` error in authenticated API calls. This should eliminate the dashboard redirect loop after login.
- 🧪 Tests: No new tests were written. Existing E2E authentication tests should be re-run to confirm the fix.
- 📁 Files: Modified `backend/src/auth.py` to update the `get_current_user_id` dependency to read the access token from the request cookie.
- 🔁 Next prompts: User to test the application again after clearing browser cookies and restarting servers.
- 🧠 Reflection: The mismatch between frontend (sending HttpOnly cookie) and backend (expecting Authorization header) was the root cause of the authentication failure. Ensuring the backend's authentication mechanism correctly reads the cookie is crucial for secure, cookie-based authentication flows.

## Evaluation notes (flywheel)

- Failure modes observed: Backend failing to recognize authenticated requests due to incorrect token extraction from cookies.
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): If the issue persists, carefully examine browser developer tools for cookie presence and network requests to ensure cookies are being sent with API calls.
