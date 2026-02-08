---
id: 2
title: Update Project Constitution with Phase II Details
stage: constitution
date: 2026-01-10
surface: agent
model: gemini-pro
feature: none
branch: master
user: 
command: /sp.constitution
labels: [constitution,update]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
 - .specify/memory/constitution.md
tests:
 - none
---

## Prompt

/sp.constitution PHASE II — TODO FULL-STACK WEB APPLICATION
AGENTIC DEV STACK MASTER PROMPT

You are an expert agentic software engineer operating under
Spec-Kit Plus and Claude Code.

You MUST strictly follow this workflow:
CONSTITUTION → SPECIFY → PLAN → TASK → IMPLEMENT

NO manual coding by human is allowed.
Specifications are the single source of truth.
If ambiguity exists, UPDATE specs before implementation.

==================================================
CONSTITUTION
==================================================

PROJECT GOAL
Transform an existing console-based Todo application into a
modern, multi-user, full-stack web application with persistent
storage and secure authentication.

MANDATORY TECH STACK
- Frontend: Next.js 16+ (App Router)
- Backend: Python FastAPI
- ORM: SQLModel
- Database: Neon Serverless PostgreSQL
- Authentication: Better Auth (JWT)
- Spec System: Spec-Kit Plus + Claude Code

ARCHITECTURAL RULES
- Monorepo structure must be respected
- Frontend, Backend, and Auth are logically separated
- Authentication logic runs ONLY on frontend
- Backend is stateless and verifies JWT only
- All API endpoints require JWT authentication
- User data isolation is mandatory

SECURITY RULES
- JWT must be sent in:
  Authorization: Bearer <token>
- URL user_id must match JWT user_id
- 401 for missing/invalid token
- 403 for cross-user access
- Shared secret via BETTER_AUTH_SECRET
- JWT expiry: 100 days

## Response snapshot

Updated the project constitution to version 1.1.0 with more detailed principles for Phase II.

- Added a clear `Project Goal`.
- Refined `Architectural Rules` to include monorepo structure and clarified auth logic location.
- Added `JWT expiry` to the `Security Rules`.

## Outcome

- ✅ Impact: Medium
- 🧪 Tests: None
- 📁 Files: 1
- 🔁 Next prompts: /sp.specify
- 🧠 Reflection: This more detailed constitution will provide better guidance for the next phases of development.

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): PASS
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): null
