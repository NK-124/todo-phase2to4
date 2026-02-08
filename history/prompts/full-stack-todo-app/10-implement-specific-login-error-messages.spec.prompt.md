---
id: 10
title: Implement specific login error messages
stage: spec
date: 2026-02-06
surface: agent
model: claude-3-opus
feature: full-stack-todo-app
branch: main
user: user
command: null
labels: ["feature", "authentication", "error-handling", "backend", "frontend"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files_yaml:
  - backend/src/exceptions.py
  - backend/src/services/auth_service.py
  - backend/src/api/auth.py
  - frontend/src/app/(auth)/login/page.tsx
tests_yaml: []
prompt_text: |
  The user requested specific login error messages:
  1. When a user provides the correct email but a wrong password, display "password is not right".
  2. When a user's email is not found, display "email not found, sign up".
RESPONSE_TEXT: |
  The backend has been modified to provide specific error messages for login failures.
  1.  New exceptions (`UserNotFoundException` and `IncorrectPasswordException`) were defined in `backend/src/exceptions.py`.
  2.  The `authenticate_user` method in `backend/src/services/auth_service.py` was updated to raise these specific exceptions based on whether the user's email was not found or the provided password was incorrect.
  3.  The `login_for_access_token` endpoint in `backend/src/api/auth.py` was modified to catch these exceptions and return appropriate HTTP responses with the user-facing messages "Email not found, sign up" (for `UserNotFoundException` with 404 status) or "Password is not right" (for `IncorrectPasswordException` with 401 status).
  The frontend (`frontend/src/app/(auth)/login/page.tsx`) already possessed the necessary error handling logic to display the `detail` message from the backend's `HTTPException`, thus no direct changes were required on the frontend to display these new messages.
outcome: Specific login error messages have been implemented on the backend and are expected to be displayed by the frontend. The user has been instructed to verify.
evaluation: Awaiting user confirmation.
---