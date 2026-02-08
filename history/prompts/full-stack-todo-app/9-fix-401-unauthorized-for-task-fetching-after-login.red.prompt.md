---
id: 9
title: Fix 401 Unauthorized for task fetching after login (Frontend `credentials: 'include'`)
stage: green
date: 2026-02-06
surface: agent
model: claude-3-opus
feature: full-stack-todo-app
branch: main
user: user
command: null
labels: ["bug-fix", "authentication", "cookie", "frontend", "backend"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files_yaml:
  - backend/src/api/auth.py
  - backend/src/auth.py
  - frontend/src/lib/api.ts
tests_yaml: []
prompt_text: |
  The user reported a persistent `401 Unauthorized` error when attempting to fetch tasks after a successful login. The initial server logs showed `DEBUG: Token from cookie in get_current_user_id: None`, indicating the authentication token was not being retrieved from the cookie by the backend.

  After an initial attempt to fix the issue by removing `domain="localhost"` from the `set_cookie` calls in `backend/src/api/auth.py` and verifying by re-adding a debug print, the logs still indicated that `Token from cookie in get_current_user_id: None`.

  The problem was narrowed down to the frontend not sending the `access_token` cookie with cross-origin requests, despite the backend setting it.
RESPONSE_TEXT: |
  The investigation identified that the frontend's API calls were not including credentials (cookies) in cross-origin requests. The `fetchApi` function in `frontend/src/lib/api.ts` was missing the `credentials: 'include'` option.

  The following actions were taken:
  1.  Modified `backend/src/api/auth.py` to remove `domain="localhost"` from `set_cookie` calls for both `access_token` and `user_id`. (Initial attempted fix)
  2.  Added and then removed a debug print statement in `backend/src/auth.py` to confirm the cookie was not being received by the backend.
  3.  Modified `frontend/src/lib/api.ts` to add `credentials: 'include'` to the `fetch` options within the `fetchApi` function.
  4.  Removed the debug print statement from `backend/src/auth.py` again.

  The user has been instructed to restart both frontend and backend servers and retest the authentication flow to verify the fix.
outcome: The frontend's API request mechanism was updated to correctly send authentication cookies. The user has been asked to verify the fix.
evaluation: Awaiting user confirmation.
---