# Tasks: Gemini Chatbot Integration (Phase III)

**Input**: Design documents from `specs/001-full-stack-todo-app/`
**Prerequisites**: plan.md, spec.md

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `backend/src/`, `frontend/src/`

## Phase 1: Setup & Database Foundation 🎯 MVP (Database Priority: P1)

**Purpose**: Establish foundational database schema and environment for Gemini integration.

- [x] T001 Create conversations/messages tables with model_used field in `/backend/src/models/`
    *   **Description**: Define `Conversation` and `Message` SQLModel classes. The `Message` table must include `id`, `conversation_id`, `role`, `content`, `model_used`, `created_at` fields. The `Conversation` table must include `id`, `user_id`, `created_at`, `updated_at` fields.
    *   **Location**: `/backend/src/models/conversation.py`, `/backend/src/models/message.py`
    *   **Dependencies**: None
    *   **Acceptance Criteria**: Database schema includes `conversations` and `messages` tables with specified fields, accessible via SQLModel.
- [x] T002 Add SQLModel relationships for conversations/messages in `/backend/src/models/`
    *   **Description**: Establish foreign key relationships: `messages.conversation_id` → `conversations.id`, `conversations.user_id` → `users.id`.
    *   **Location**: `/backend/src/models/conversation.py`, `/backend/src/models/message.py`
    *   **Dependencies**: T001
    *   **Acceptance Criteria**: SQLModel relationships are correctly defined and validated by ORM.
- [x] T003 Environment setup (GEMINI_API_KEY, JWT config) in `/backend/src/config.py` (or environment variables)
    *   **Description**: Configure `GEMINI_API_KEY` and ensure JWT secret is accessible for backend services.
    *   **Location**: `.env` file, `/backend/src/config.py`
    *   **Dependencies**: None
    *   **Acceptance Criteria**: `GEMINI_API_KEY` and JWT configuration are loaded and accessible by backend services.

---

## Phase 2: Backend Core Development (Backend Core Priority: P1)

**Purpose**: Develop the core backend services and API endpoint for Gemini interaction and task management.

- [x] T004 MCP server with 5 tools (add_task, list_tasks, complete_task, delete_task, update_task) in `/backend/mcp_server.py`
    *   **Description**: Implement or update the MCP server to expose the 5 specified task management tools. Each tool must validate JWT and `user_id`.
    *   **Location**: `/backend/mcp_server.py`
    *   **Dependencies**: T002
    *   **Acceptance Criteria**: All 5 MCP tools are exposed and correctly validate `user_id` and JWT tokens.
- [x] T005 Gemini service (google.generativeai, function calling, model selection) in `/backend/services/gemini_service.py`
    *   **Description**: Create a service to configure and interact with the `google.generativeai` library, including defining function schemas for MCP tools and handling function calling responses.
    *   **Location**: `/backend/services/gemini_service.py`
    *   **Dependencies**: T003, T004
    *   **Acceptance Criteria**: Gemini service can successfully make API calls, define function schemas, and process function calling.
- [x] T006 Chat API endpoint (/api/{user_id}/chat) with JWT validation in `/backend/routes/chat.py`
    *   **Description**: Implement the POST `/api/{user_id}/chat` endpoint, handling JWT validation, conversation management (fetch history/create new), and calling the Gemini service.
    *   **Location**: `/backend/routes/chat.py`
    *   **Dependencies**: T002, T005
    *   **Acceptance Criteria**: Chat endpoint accepts messages, validates JWT, interacts with Gemini, and saves conversation history.

---

## Phase 3: Frontend Chat UI (Frontend Priority: P2)

**Purpose**: Develop the custom frontend chat interface for user interaction with the Gemini chatbot.

- [x] T007 Custom chat UI components (no ChatKit) in `/frontend/src/components/chat/`
    *   **Description**: Develop reusable React components for the chat interface, including message display, input, typing indicators, and tool status.
    *   **Location**: `/frontend/src/components/chat/MessageDisplay.tsx`, `/frontend/src/components/chat/ChatInput.tsx`, etc.
    *   **Dependencies**: None (can be parallel with backend tasks up to a point)
    *   **Acceptance Criteria**: Chat UI components are developed and visually consistent with Next.js/Tailwind CSS.
- [x] T008 Chat page (/app/chat/page.tsx) with message state in `/frontend/src/app/chat/page.tsx`
    *   **Description**: Implement the main chat page, integrating custom UI components, handling local message state, and managing JWT authentication for API calls.
    *   **Location**: `/frontend/src/app/chat/page.tsx`
    *   **Dependencies**: T007
    *   **Acceptance Criteria**: The chat page renders correctly, allows message input, and displays conversation flow.

---

## Phase 4: Integration & Quality Assurance (Integration Priority: P3)

**Purpose**: Connect frontend and backend, ensure overall system quality, and finalize documentation.

- [x] T009 API client for Gemini chat endpoint in `/frontend/src/lib/api.ts`
    *   **Description**: Create/update the frontend API client to interact with the new `/api/{user_id}/chat` endpoint, handling request/response formats and authentication.
    *   **Location**: `/frontend/src/lib/api.ts`
    *   **Dependencies**: T006, T008
    *   **Acceptance Criteria**: Frontend can successfully send messages to and receive responses from the chat API.
- [x] T010 Testing (unit, integration, E2E)
    *   **Description**: Implement unit tests for `gemini_service.py`, integration tests for the chat endpoint, and E2E tests for key user journeys.
    *   **Location**: `/backend/tests/services/test_gemini_service.py`, `/backend/tests/routes/test_chat_api.py`, `/frontend/tests/e2e/chat.spec.ts`
    *   **Dependencies**: T006, T009
    *   **Acceptance Criteria**: All defined tests pass, ensuring functionality and robustness.
- [x] T011 Documentation in `/docs/` or `README.md`
    *   **Description**: Update project documentation to reflect the new Gemini chatbot feature, including setup, usage, and API details.
    *   **Location**: `/docs/gemini-chat.md`, `README.md`
    *   **Dependencies**: T009
    *   **Acceptance Criteria**: Documentation is complete and up-to-date for the new feature.
- [x] T012 Model selector (Flash vs Pro logic) in `/backend/services/gemini_service.py`
    *   **Description**: Implement the logic within the Gemini service to dynamically select between `gemini-1.5-flash` and `gemini-1.5-pro` based on complexity, user request, or fallback conditions.
    *   **Location**: `/backend/services/gemini_service.py`
    *   **Dependencies**: T005
    *   **Acceptance Criteria**: Gemini service correctly applies model selection logic for different scenarios.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup & Database Foundation (Phase 1)**: No dependencies - can start immediately
- **Backend Core Development (Phase 2)**: Depends on Phase 1 completion
- **Frontend Chat UI (Phase 3)**: Can run in parallel with Phase 2 after T006 (Chat API endpoint) is complete for integration.
- **Integration & Quality Assurance (Phase 4)**: Depends on Phase 2 and Phase 3 completion.

### Task Dependencies (Sequential within phases as defined by priorities)

- T001 → T002
- T002 → T004
- T003 (Parallel)
- T004 → T005
- T005 → T006
- T006 → T009
- T007 (Parallel)
- T007 → T008
- T008 → T009
- T009 → T010, T011
- T005 → T012

### Parallel Opportunities

- T003 (Environment setup) can run in parallel with T001 and T002.
- T007 (Custom chat UI components) can start once the overall project structure is defined.
- Once Phase 2 (Backend Core Development) is complete, parts of Phase 3 (Frontend Chat UI) and some integration tasks can begin.

---

## Implementation Strategy

### MVP First

1. Complete Phase 1: Setup & Database Foundation
2. Complete Phase 2: Backend Core Development (critical for frontend integration)
3. Complete Phase 3: Frontend Chat UI (minimum viable components for a chat interface)
4. Complete T009 (API client) for basic frontend-backend chat interaction.
5. **STOP and VALIDATE**: Test basic chat functionality (sending messages, receiving responses).
6. Deploy/demo if ready

### Incremental Delivery

1. **Foundation Ready**: Complete Phase 1.
2. **Backend Chat Ready**: Complete Phase 2.
3. **Basic Chat UI**: Complete Phase 3 + T009. Test independently.
4. **Full Feature & QA**: Complete T010, T011, T012. Test all aspects.

---

## Notes

- Tasks T001 to T012 are provided in priority order to guide implementation.
- Each user story (or in this case, logical component phase) should be independently completable and testable.
- Verify tests fail before implementing.
- Commit after each task or logical group.
- Stop at any checkpoint to validate story independently.
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence