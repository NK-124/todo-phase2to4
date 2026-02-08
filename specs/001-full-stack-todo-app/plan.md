# Implementation Plan: Gemini Chatbot Integration (Phase III)

**Branch**: `001-full-stack-todo-app` | **Date**: 2026-02-06 | **Spec**: E:\todo-app-phase2\specs\001-full-stack-todo-app\spec.md
**Input**: Feature specification from /sp.specify command

## Summary

Implement Phase III Gemini Chatbot for natural language task management, conversational context, and error recovery. The solution involves a custom Next.js UI, FastAPI backend with MCP and Gemini API integration, and a Neon PostgreSQL database with extensions for conversations and messages.

## Technical Context

**Language/Version**: Python (FastAPI) / Next.js 14
**Primary Dependencies**: FastAPI, google.generativeai, SQLModel, MCP SDK
**Storage**: Neon Serverless PostgreSQL + conversations/messages tables
**Testing**: Unit tests for Gemini service (mock API responses), Integration tests for chat endpoint, E2E tests with simulated user conversations (both Flash and Pro model behaviors).
**Target Platform**: Web (desktop/mobile responsive)
**Project Type**: AI-driven Web Application (Frontend/Backend)
**Performance Goals**: Chat response time < 3 seconds for 95% of requests (accounting for Gemini latency), Support 100 concurrent users. Database queries for conversation history must be indexed.
**Constraints**: Stateless backend, JWT authentication (Phase II compatible), Gemini API key on backend only, Rate limiting on chat endpoint (10 requests/minute per user).
**Scale/Scope**: Multi-user AI chatbot for task management with natural language, conversational context, and error recovery, building upon the existing todo application.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- [x] **Spec-Driven**: Does this plan derive directly from an approved `spec.md`? Yes, this plan is derived from the feature specification provided in the prompt.
- [x] **Stateless Backend**: Does the backend design avoid server-side sessions? Yes, the backend is stateless, fetching conversation history from the database for each request.
- [x] **JWT Authentication**: Are all new endpoints protected by Better Auth JWT validation? Yes, JWT token is required for all API endpoints.
- [x] **User Data Isolation**: Is there a clear mechanism to ensure the `user_id` from the JWT is used in all data queries? Yes, MCP tools validate `user_id` matches the authenticated user and `user_id` in URL must match JWT subject.
- [x] **Logical Separation**: Does the proposed structure maintain a clean separation between frontend, backend, and auth logic? Yes, separate Frontend (Next.js UI), Backend (FastAPI + MCP + Gemini API), and Auth (JWT).
- [ ] **Tech Stack Compliance**: Does the plan exclusively use the mandated technology stack (Next.js, FastAPI, SQLModel, Neon)?
    -   **VIOLATION**: Constitution mandates Next.js 16+, plan uses Next.js 14. [NEEDS CLARIFICATION: Which Next.js version (14 or 16+) should be adhered to for the frontend? If 16+, the plan needs adjustment.]
    -   **VIOLATION**: Constitution states "Spec System: Spec-Kit Plus + Claude Code". This project uses Gemini. [NEEDS CLARIFICATION: Should the constitution's 'Spec System' section be updated from 'Claude Code' to 'Gemini Code' to reflect the current project context, or is 'Claude Code' referring to a different aspect?]

## Project Structure

### Documentation (this feature)

```text
specs/001-full-stack-todo-app/
├── plan.md              # This file
├── spec.md              # Existing feature spec
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── contracts/           # Phase 1 output
│   └── api.yaml         # e.g., OpenAPI spec for Chat API
└── quickstart.md        # Phase 1 output
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── routes/
│   │   └── chat.py
│   ├── services/
│   │   └── gemini_service.py
│   └── mcp_server.py
│   ├── models/           # Existing
│   ├── api/              # Existing
│   └── ...               # Existing backend files
└── tests/

frontend/
├── src/
│   ├── app/
│   │   └── chat/
│   │       └── page.tsx
│   ├── components/       # Existing
│   └── ...               # Existing frontend files
└── tests/
```

**Structure Decision**: The project will extend the existing `backend` and `frontend` monorepo structure. New chat-specific routes, services, and UI components will be added within their respective application directories.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| Next.js Version Mismatch | Adhering to the plan's Next.js 14 would introduce a version inconsistency with the constitution's Next.js 16+ mandate. | Updating the constitution to allow Next.js 14 without strong justification would violate the "Constitution as highest-level governing document" principle. Conversely, adjusting the plan to Next.js 16+ without clarification might introduce unforeseen compatibility issues or development overhead for the current phase. |
| Spec System "Claude Code" | The project is using Gemini for AI components, making the "Claude Code" reference in the constitution's "Spec System" outdated and potentially confusing for future development or audits. | Leaving the "Claude Code" reference would create ambiguity regarding the officially sanctioned AI spec system. Changing it without understanding if "Claude Code" refers to something beyond the LLM vendor (e.g., a specific methodology or tool suite that is still relevant) could inadvertently remove a critical piece of guidance. |