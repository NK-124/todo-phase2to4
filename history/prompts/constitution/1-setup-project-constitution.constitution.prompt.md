---
id: 1
title: Setup Project Constitution
stage: constitution
date: 2026-01-10
surface: agent
model: gemini-pro
feature: none
branch: master
user: 
command: /sp.constitution
labels: [constitution,setup]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
 - .specify/memory/constitution.md
 - .specify/templates/plan-template.md
tests:
 - none
---

## Prompt

/sp.constitution You are an expert agentic software engineer using Spec-Kit Plus.

GOVERNING RULES
- Follow Agentic Dev Stack strictly
- Workflow: Constitution → Spec → Plan → Tasks → Implement
- NO manual coding by human
- Specifications are the source of truth
- Update specs before implementation if needed
- Frontend, Backend, and Auth are logically separated
- Authentication uses Better Auth with JWT
- Backend is stateless and verifies JWT only
- All API endpoints require JWT authentication
- User data isolation is mandatory

TECH STACK (MANDATORY)
- Frontend: Next.js 16+ (App Router)
- Backend: FastAPI (Python)
- ORM: SQLModel
- Database: Neon Serverless PostgreSQL
- Auth: Better Auth (JWT)
- Spec-Driven: Spec-Kit Plus + Claude Code

SECURITY RULES
- JWT token required on every API request
- Authorization: Bearer <token>
- URL user_id must match JWT user_id
- 401 for unauthenticated
- 403 for cross-user access
- Shared secret via BETTER_AUTH_SECRET

Acknowledge and proceed to read specifications.

## Response snapshot

Updated the project constitution and related templates.

- Updated `.specify/memory/constitution.md` with the new principles.
- Updated `.specify/templates/plan-template.md` to reflect the new constitution.

## Outcome

- ✅ Impact: High
- 🧪 Tests: None
- 📁 Files: 2
- 🔁 Next prompts: /sp.specify
- 🧠 Reflection: The constitution provides a solid foundation for the project.

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): PASS
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): null
