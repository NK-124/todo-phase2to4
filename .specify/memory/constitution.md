<!--
version_change: "1.2.0 -> 1.3.0"
modified_principles:
  - "Security First" (updated detail)
  - "API Compatibility" (new)
  - "Error Resilience" (new)
  - "Custom UI Development" (new)
added_sections: []
removed_sections: []
templates_requiring_updates:
  - ".specify/templates/plan-template.md ⚠ pending"
  - ".specify/templates/spec-template.md ⚠ pending"
  - ".specify/templates/tasks-template.md ⚠ pending"
  - ".specify/templates/commands/*.md ⚠ pending"
todos: []
-->
# todo-app-phase2 Constitution

## Project Goal
Transform an existing console-based Todo application into a modern, multi-user, full-stack web application with persistent storage and secure authentication.

## Core Principles

### I. Agentic Workflow
- You MUST strictly follow this workflow: CONSTITUTION → SPECIFY → PLAN → TASK → IMPLEMENT.
- NO manual coding by human is allowed.
- Specifications are the single source of truth. If ambiguity exists, UPDATE specs before implementation.

### II. Spec-Driven Development
- Specifications are the single source of truth for all implementation work.
- If changes are needed, the specification must be updated before implementation begins.

### III. Architectural Rules
- A Monorepo structure must be respected.
- Frontend, Backend, and Auth are logically separated.
- Authentication logic runs ONLY on the frontend.
- The Backend is stateless and only verifies JWTs; it does not manage session state.
- All API endpoints require JWT authentication.
- User data isolation is mandatory.

## Technology Stack

- **Frontend**: Next.js 16+ (App Router)
- **Backend**: Python FastAPI
- **ORM**: SQLModel
- **Database**: Neon Serverless PostgreSQL
- **Authentication**: Better Auth (JWT)
- **Spec System**: Spec-Kit Plus + Claude Code

## Security Rules

- **Authentication**: A valid JWT must be sent in the `Authorization: Bearer <token>` header for every API request.
- **Authorization**: The `user_id` in the request URL or body must match the `user_id` within the JWT payload.
- **Error Responses**:
  - Return `401 Unauthorized` for any request lacking a valid or unexpired JWT.
  - Return `403 Forbidden` for any authenticated request that attempts to access another user's data.
- **Secrets**: The shared secret for JWT signing must be managed via the `BETTER_AUTH_SECRET` environment variable.
- **Token Expiry**: JWTs MUST be configured to expire in 100 days.

## Phase III: AI Chatbot Principles (Gemini Edition)

### 1. AI-Native Design Principle
- All user interactions MUST be accessible via natural language. The system MUST interpret intent, not just parse commands.

### 2. Gemini API Integration
- The system MUST use Google's Gemini API instead of OpenAI. It MUST be configured for chat completions with function calling capabilities.

### 3. Custom UI Development
- The system MUST build custom chat interface using Next.js/Tailwind since OpenAI ChatKit is not compatible with Gemini.

### 4. MCP Tool Standardization
- Every task operation MUST be exposed as an MCP tool with consistent parameter naming, error handling, and return formats.

### 5. Stateless Architecture
- NO conversational state in memory. All state (conversations, messages) MUST persist to the database. Each request MUST be independently processable.

### 6. Agent Behavior Guidelines
- AI agents SHOULD confirm actions, handle ambiguities gracefully, and provide helpful explanations when tool execution fails.

### 7. Security First
- All MCP tool calls MUST validate `user_id` against JWT tokens. NO tool SHOULD operate across user boundaries. Gemini API key MUST NEVER be exposed to client.

### 8. Observability
- All AI tool calls MUST be logged with inputs, outputs, and timestamps for debugging and analytics.

### 9. Database Consistency
- The system MUST extend existing schema; it MUST NOT break Phase II functionality. All foreign key relationships MUST be maintained.

### 10. API Compatibility
- The chat endpoint MUST accept Phase II JWT tokens. Existing REST API MUST remain functional alongside the new chat API.

### 11. Error Resilience
- Network failures, database errors, and AI service outages MUST be handled gracefully with informative user feedback.

### 12. Gemini-Specific Configuration
- The system MUST use `google.generativeai` Python library. It MUST configure the model (gemini-1.5-pro or gemini-1.5-flash). It MUST set up function calling with proper schemas.

### 13. Cost Optimization
- The system SHOULD use Gemini Flash for standard queries, and reserve Pro for complex reasoning. It MUST implement token usage monitoring.

## Governance

- This Constitution is the highest-level governing document and supersedes all other practices or conventions.
- Amendments to this Constitution require documentation, review, and an explicit migration plan for existing components.
- All code reviews and automated checks must validate compliance with these principles.

**Version**: 1.3.0 | **Ratified**: 2026-01-10 | **Last Amended**: 2026-02-06
