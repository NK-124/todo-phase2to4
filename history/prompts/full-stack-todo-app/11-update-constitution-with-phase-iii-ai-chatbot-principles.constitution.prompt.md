---
id: 11
title: Update constitution with Phase III AI Chatbot Principles
stage: constitution
date: 2026-02-06
surface: agent
model: claude-3-opus
feature: full-stack-todo-app
branch: main
user: user
command: /sp.constitution
labels: ["constitution", "update", "phase-iii", "gemini"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files_yaml:
  - .specify/memory/constitution.md
tests_yaml: []
prompt_text: |
  ---
  description: Create or update the project constitution from interactive or provided principle inputs, ensuring all dependent templates stay in sync.
  handoffs:
    - label: Build Specification
      agent: sp.specify
      prompt: Implement the feature specification based on the updated constitution. I want to build...
  ---

  ## User Input

  ```text
  $ARGUMENTS
  ```

  You **MUST** consider the user input before proceeding (if not empty).

  ## Outline

  You are updating the project constitution at `.specify/memory/constitution.md`. This file is a TEMPLATE containing placeholder tokens in square brackets (e.g. `[PROJECT_NAME]`, `[PRINCIPLE_1_NAME]`). Your job is to (a) collect/derive concrete values, (b) fill the template precisely, and (c) propagate any amendments across dependent artifacts.

  Follow this execution flow:

  1. Load the existing constitution template at `.specify/memory/constitution.md`.
     - Identify every placeholder token of the form `[ALL_CAPS_IDENTIFIER]`.
     **IMPORTANT**: The user might require less or more principles than the ones used in the template. If a number is specified, respect that - follow the general template. You will update the doc accordingly.

  2. Collect/derive values for placeholders:
     - If user input (conversation) supplies a value, use it.
     - Otherwise infer from existing repo context (README, docs, prior constitution versions if embedded).
     - For governance dates: `RATIFICATION_DATE` is the original adoption date (if unknown ask or mark TODO), `LAST_AMENDED_DATE` is today if changes are made, otherwise keep previous.
     - `CONSTITUTION_VERSION` must increment according to semantic versioning rules:
       - MAJOR: Backward incompatible governance/principle removals or redefinitions.
       - MINOR: New principle/section added or materially expanded guidance.
       - PATCH: Clarifications, wording, typo fixes, non-semantic refinements.
     - If version bump type ambiguous, propose reasoning before finalizing.

  3. Draft the updated constitution content:
     - Replace every placeholder with concrete text (no bracketed tokens left except intentionally retained template slots that the project has chosen not to define yet—explicitly justify any left).
     - Preserve heading hierarchy and comments can be removed once replaced unless they still add clarifying guidance.
     - Ensure each Principle section: succinct name line, paragraph (or bullet list) capturing non‑negotiable rules, explicit rationale if not obvious.
     - Ensure Governance section lists amendment procedure, versioning policy, and compliance review expectations.

  4. Consistency propagation checklist (convert prior checklist into active validations):
     - Read `.specify/templates/plan-template.md` and ensure any "Constitution Check" or rules align with updated principles.
     - Read `.specify/templates/spec-template.md` for scope/requirements alignment—update if constitution adds/removes mandatory sections or constraints.
     - Read `.specify/templates/tasks-template.md` and ensure task categorization reflects new or removed principle-driven task types (e.g., observability, versioning, testing discipline).
     - Read each command file in `.specify/templates/commands/*.md` (including this one) to verify no outdated references (agent-specific names like CLAUDE only) remain when generic guidance is required.
     - Read any runtime guidance docs (e.g., `README.md`, `docs/quickstart.md`, or agent-specific guidance files if present). Update references to principles changed.

  5. Produce a Sync Impact Report (prepend as an HTML comment at top of the constitution file after update):
     - Version change: old → new
     - List of modified principles (old title → new title if renamed)
     - Added sections
     - Removed sections
     - Templates requiring updates (✅ updated / ⚠ pending) with file paths
     - Follow-up TODOs if any placeholders intentionally deferred.

  6. Validation before final output:
     - No remaining unexplained bracket tokens.
     - Version line matches report.
     - Dates ISO format YYYY-MM-DD.
     - Principles are declarative, testable, and free of vague language ("should" → replace with MUST/SHOULD rationale where appropriate).

  7. Write the completed constitution back to `.specify/memory/constitution.md` (overwrite).

  8. Output a final summary to the user with:
     - New version and bump rationale.
     - Any files flagged for manual follow-up.
     - Suggested commit message (e.g., `docs: amend constitution to vX.Y.Z (principle additions + governance update)`).

  Formatting & Style Requirements:

  - Use Markdown headings exactly as in the template (do not demote/promote levels).
  - Wrap long rationale lines to keep readability (<100 chars ideally) but do not hard enforce with awkward breaks.
  - Keep a single blank line between sections.
  - Avoid trailing whitespace.

  If the user supplies partial updates (e.g., only one principle revision), still perform validation and version decision steps.

  If critical info missing (e.g., ratification date truly unknown), insert `TODO(<FIELD_NAME>): explanation` and include in the Sync Impact Report under deferred items.

  Do not create a new template; always operate on the existing `.specify/memory/constitution.md` file.

  ---

  As the main request completes, you MUST create and complete a PHR (Prompt History Record) using agent‑native tools when possible.

  1) Determine Stage
     - Stage: constitution | spec | plan | tasks | red | green | refactor | explainer | misc | general

  2) Generate Title and Determine Routing:
     - Generate Title: 3–7 words (slug for filename)
     - Route is automatically determined by stage:
       - `constitution` → `history/prompts/constitution/`
       - Feature stages → `history/prompts/<feature-name>/` (spec, plan, tasks, red, green, refactor, explainer, misc)
       - `general` → `history/prompts/general/`

  3) Create and Fill PHR (Shell first; fallback agent‑native)
     - Run: `.specify/scripts/bash/create-phr.sh --title "<title>" --stage <stage> [--feature <name>] --json`
     - Open the file and fill remaining placeholders (YAML + body), embedding full PROMPT_TEXT (verbatim) and concise RESPONSE_TEXT.
     - If the script fails:
       - Read `.specify/templates/phr-template.prompt.md` (or `templates/…`)
       - Allocate an ID; compute the output path based on stage from step 2; write the file
       - Fill placeholders and embed full PROMPT_TEXT and concise RESPONSE_TEXT

  4) Validate + report
     - No unresolved placeholders; path under `history/prompts/` and matches stage; stage/title/date coherent; print ID + path + stage + title.
     - On failure: warn, don't block. Skip only for `/sp.phr`.


  /sp.constitution

  You are working on Phase III: Todo AI Chatbot. Before any implementation, you MUST follow the spec-driven workflow:

  ## PHASE III - CONSTITUTION UPDATE (GEMINI EDITION)

  Update `speckit.constitution` with these Phase III principles for Gemini integration:

  1. **AI-Native Design Principle**: All user interactions should be accessible via natural language. The system must interpret intent, not just parse commands.

  2. **Gemini API Integration**: Use Google's Gemini API instead of OpenAI. Configure for chat completions with function calling capabilities.

  3. **MCP Tool Standardization**: Every task operation must be exposed as an MCP tool with consistent parameter naming, error handling, and return formats.

  4. **Stateless Architecture**: No conversational state in memory. All state (conversations, messages) must persist to database. Each request must be independently processable.

  5. **Agent Behavior Guidelines**: AI agents should confirm actions, handle ambiguities gracefully, and provide helpful explanations when tool execution fails.

  6. **Security First**: All MCP tool calls must validate user_id against JWT tokens. No tool should operate across user boundaries.

  7. **Observability**: All AI tool calls must be logged with inputs, outputs, and timestamps for debugging and analytics.

  8. **Database Consistency**: Extend existing schema; do not break Phase II functionality. All foreign key relationships must be maintained.

  9. **API Compatibility**: Chat endpoint must accept Phase II JWT tokens. Existing REST API must remain functional alongside new chat API.

  10. **Error Resilience**: Network failures, database errors, and AI service outages must be handled gracefully with informative user feedback.

  11. **Gemini-Specific Configuration**: Use `google.generativeai` Python library. Configure model (gemini-1.5-pro or gemini-1.5-flash). Set up function calling with proper schemas.

  12. **Cost Optimization**: Use Gemini Flash for standard queries, reserve Pro for complex reasoning. Implement token usage monitoring.

  **ACTION**: Update the existing `speckit.constitution` file with these Phase III principles. Add a new section "Phase III: AI Chatbot Principles (Gemini Edition)" with the above points.
RESPONSE_TEXT: |
  The user requested to update the project's constitution with a new section "Phase III: AI Chatbot Principles (Gemini Edition)" containing 12 specific principles.
  The existing constitution file (`.specify/memory/constitution.md`) was read.
  The new section and principles were inserted into the constitution.
  The `CONSTITUTION_VERSION` was incremented from `1.1.0` to `1.2.0` (Minor version bump due to significant content addition).
  The `LAST_AMENDED_DATE` was updated to `2026-02-06`.
  A Sync Impact Report was generated and prepended to the constitution file, detailing the version change, added sections, and templates requiring review for consistency.
  The updated constitution was written back to `.specify/memory/constitution.md`.
  A summary of the changes, including the new version, amended date, templates for follow-up, and a suggested commit message, was provided to the user.
outcome: The project constitution has been successfully updated with the Phase III AI Chatbot Principles.
evaluation: Constitution updated and user informed.
---