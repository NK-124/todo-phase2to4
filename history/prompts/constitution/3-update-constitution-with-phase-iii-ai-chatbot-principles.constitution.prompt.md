---
id: 3
title: Update constitution with Phase III AI chatbot principles
stage: constitution
date: 2026-02-06
surface: agent
model: gemini-1.5-flash
feature: none
branch: TODO: BRANCH
user: TODO: USER
command: "/sp.constitution PHASE III - CONSTITUTION UPDATE (GEMINI EDITION)

Update speckit.constitution with these Phase III principles for Gemini integration:

1. **AI-Native Design Principle**: All user interactions should be accessible via natural language. The system must interpret intent, not just parse commands.

2. **Gemini API Integration**: Use Google's Gemini API with function calling capabilities instead of OpenAI stack.

3. **Custom UI Development**: Build custom chat interface using Next.js/Tailwind since OpenAI ChatKit is not compatible with Gemini.

4. **MCP Tool Standardization**: Every task operation must be exposed as an MCP tool with consistent parameter naming, error handling, and return formats.

5. **Stateless Architecture**: No conversational state in memory. All state (conversations, messages) must persist to database. Each request must be independently processable.

6. **Agent Behavior Guidelines**: AI agents should confirm actions, handle ambiguities gracefully, and provide helpful explanations when tool execution fails.

7. **Security First**: All MCP tool calls must validate user_id against JWT tokens. No tool should operate across user boundaries. Gemini API key must NEVER be exposed to client.

8. **Observability**: All AI tool calls must be logged with inputs, outputs, and timestamps for debugging and analytics.

9. **Database Consistency**: Extend existing schema; do not break Phase II functionality. All foreign key relationships must be maintained.

10. **API Compatibility**: Chat endpoint must accept Phase II JWT tokens. Existing REST API must remain functional alongside new chat API.

11. **Gemini-Specific Configuration**: Use `google.generativeai` Python library. Configure model (gemini-1.5-pro or gemini-1.5-flash). Set up function calling with proper schemas.

12. **Cost Optimization**: Use Gemini Flash for standard queries, reserve Pro for complex reasoning. Implement token usage monitoring.

13. **Frontend Independence**: Build custom chat UI components since OpenAI ChatKit is not available for Gemini.

**ACTION**: Update the existing `speckit.constitution` file with these Phase III principles. Add a new section "Phase III: AI Chatbot Principles (Gemini Edition)" with the above points."
labels: [constitution, phase-iii, gemini]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
- .specify/memory/constitution.md
tests:
- []
---

## Prompt

/sp.constitution PHASE III - CONSTITUTION UPDATE (GEMINI EDITION)

Update speckit.constitution with these Phase III principles for Gemini integration:

1. **AI-Native Design Principle**: All user interactions should be accessible via natural language. The system must interpret intent, not just parse commands.

2. **Gemini API Integration**: Use Google's Gemini API with function calling capabilities instead of OpenAI stack.

3. **Custom UI Development**: Build custom chat interface using Next.js/Tailwind since OpenAI ChatKit is not compatible with Gemini.

4. **MCP Tool Standardization**: Every task operation must be exposed as an MCP tool with consistent parameter naming, error handling, and return formats.

5. **Stateless Architecture**: No conversational state in memory. All state (conversations, messages) must persist to database. Each request must be independently processable.

6. **Agent Behavior Guidelines**: AI agents should confirm actions, handle ambiguities gracefully, and provide helpful explanations when tool execution fails.

7. **Security First**: All MCP tool calls must validate user_id against JWT tokens. No tool should operate across user boundaries. Gemini API key must NEVER be exposed to client.

8. **Observability**: All AI tool calls must be logged with inputs, outputs, and timestamps for debugging and analytics.

9. **Database Consistency**: Extend existing schema; do not break Phase II functionality. All foreign key relationships must be maintained.

10. **API Compatibility**: Chat endpoint must accept Phase II JWT tokens. Existing REST API must remain functional alongside new chat API.

11. **Gemini-Specific Configuration**: Use `google.generativeai` Python library. Configure model (gemini-1.5-pro or gemini-1.5-flash). Set up function calling with proper schemas.

12. **Cost Optimization**: Use Gemini Flash for standard queries, reserve Pro for complex reasoning. Implement token usage monitoring.

13. **Frontend Independence**: Build custom chat UI components since OpenAI ChatKit is not available for Gemini.

**ACTION**: Update the existing `speckit.constitution` file with these Phase III principles. Add a new section "Phase III: AI Chatbot Principles (Gemini Edition)" with the above points.

## Response snapshot

Updated the project constitution with new Phase III AI chatbot principles, including new version `1.3.0` and `LAST_AMENDED_DATE` `2026-02-06`.

## Outcome

- ✅ Impact: Constitution updated with new Phase III principles for Gemini integration.
- 🧪 Tests: N/A (documentation update)
- 📁 Files: `.specify/memory/constitution.md` updated.
- 🔁 Next prompts: Continue with building the specification based on the updated constitution.
- 🧠 Reflection: Successfully updated the constitution by merging user input with existing content, handling versioning and dates. The script for PHR creation failed, so the PHR was created agent-natively.

## Evaluation notes (flywheel)

- Failure modes observed: The powershell script for PHR creation failed, requiring agent-native fallback.
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Investigate why the `create-phr.ps1` or `.sh` script wasn't found/executed correctly on Windows and consider adding a robust, platform-agnostic PHR creation method.
