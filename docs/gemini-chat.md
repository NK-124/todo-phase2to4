# Gemini Chatbot Feature

This document outlines the setup, usage, and API details for the Gemini Chatbot integration.

## Setup

### Environment Variables

Ensure the following environment variables are set in your `.env` file (backend):

- `GEMINI_API_KEY`: Your API key for Google Gemini.

### Database Migrations

Run database migrations to include the `conversations` and `messages` tables.

```bash
# Example command (adjust based on your ORM/migration tool)
# alembic upgrade head
```

## Usage

### Frontend

Navigate to the `/chat` route in the frontend application to access the chatbot UI.

### API Endpoint

The chat functionality is exposed via a POST endpoint:

`POST /api/{user_id}/chat`

**Request Body:**

```json
{
  "message_content": "string",
  "conversation_id": "uuid" (optional),
  "use_pro_model": "boolean" (optional, default: false)
}
```

**Response Body:**

```json
{
  "conversation_id": "uuid",
  "response": "string",
  "tool_calls": [],
  "executed_tool_outputs": [],
  "model_used": "string"
}
```

## API Details

The Gemini chatbot utilizes the `google.generativeai` library with function calling capabilities to interact with the task management tools.

### Available Tools:

- `add_task`: Add a new task.
- `list_tasks`: List user's tasks.
- `complete_task`: Mark a task as complete.
- `delete_task`: Delete a task.
- `update_task`: Update a task's details.

---

**Note**: This documentation will be further expanded with more details on error handling, model selection logic, and advanced usage patterns.
