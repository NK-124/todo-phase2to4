# [T005] Gemini service for API interaction and function calling

import os
import traceback
import re
import json
from typing import Optional, List
from uuid import UUID

from huggingface_hub import InferenceClient

from ..config import get_settings
from ..models.conversation_state import ConversationStateEnum # Import ConversationStateEnum

class HuggingFaceService:
    def __init__(self):
        settings = get_settings()
        self.hf_client = InferenceClient(token=settings.HF_API_KEY)

        self.model_flash_id = "HuggingFaceH4/zephyr-7b-beta"
        self.model_pro_id = "mistralai/Mistral-7B-Instruct-v0.2"

        # Simplified function declarations for Hugging Face prompt engineering
        self.function_declarations = [
            {
                "name": "add_task",
                "description": "Adds a new task for the user. Extract a concise, action-oriented title (string value) from the user's main intent. Put ALL other relevant details from the CURRENT user message into the description (string value). If no additional details are explicitly provided in the CURRENT user message, the description should be a brief elaboration or paraphrase of the title itself. IMPORTANT: DO NOT INVENT or HALLUCINATE any details not explicitly present in the user's CURRENT message. Example 1: User says 'add a task to call mom about her birthday'. Tool call: `{\"tool\": \"add_task\", \"args\": {\"title\": \"Call mom\", \"description\": \"About her birthday\"}}`. Example 2: User says 'add a task i date tomorrow'. Tool call: `{\"tool\": \"add_task\", \"args\": {\"title\": \"Date tomorrow\", \"description\": \"Date tomorrow\"}}`.",
                "parameters": {
                    "title": {"type": "string", "description": "A concise, action-oriented title for the task, e.g., 'Call mom', 'Date tomorrow'. This should be a string value. This is required."},
                    "description": {"type": "string", "description": "ALL other relevant details for the task from the CURRENT user message, not included in the title. If no other details are present, this should be a brief elaboration or paraphrase of the title. This should be a string value."},
                },
                "required": ["title"],
            },
            {
                "name": "list_tasks",
                "description": "Lists all tasks for the user. Trigger this tool when the user asks to 'list my tasks', 'my tasks', or 'view tasks'.",
                "parameters": {},
                "required": [],
            },
            {
                "name": "complete_task",
                "description": "Marks a task as complete for the user. Identify the task by its UUID string (task_id) or its title (string). If the user does not provide an identifier, ask them to provide one. You can suggest they use the `list_tasks` tool to find the correct `task_id` or title.",
                "parameters": {
                    "task_id": {"type": "string", "description": "The UUID string of the task to complete. This must be a valid UUID. Mutually exclusive with title."},
                    "title": {"type": "string", "description": "The title of the task to complete. Mutually exclusive with task_id."},
                },
                "required": [], # No longer strictly required if title can be used
            },
            {
                "name": "delete_task",
                "description": "Deletes a task for the user. Identify the task by its UUID string (task_id) or its title (string). If the user does not provide an identifier, ask them to provide one. You can suggest they use the `list_tasks` tool to find the correct `task_id` or title.",
                "parameters": {
                    "task_id": {"type": "string", "description": "The UUID string of the task to delete. This must be a valid UUID. Mutually exclusive with title."},
                    "title": {"type": "string", "description": "The title of the task to delete. Mutually exclusive with task_id."},
                },
                "required": [], # No longer strictly required if title can be used
            },
            {
                "name": "update_task",
                "description": "Updates an existing task for the user. Identify the task to update by its UUID string (task_id) or its current title (search_title). If no identifier is provided, ask for one. You can suggest they use the `list_tasks` tool to find the correct `task_id` or title.",
                "parameters": {
                    "task_id": {"type": "string", "description": "The UUID string of the task to update. This must be a valid UUID. Mutually exclusive with search_title."},
                    "search_title": {"type": "string", "description": "The current title of the task to update. Mutually exclusive with task_id."},
                    "title": {"type": "string", "description": "An optional new title for the task."},
                    "description": {"type": "string", "description": "An optional new description for the task."},
                    "is_completed": {"type": "boolean", "description": "An optional new completion status for the task."},
                },
                "required": [], # No longer strictly required if task_id or search_title can be used
            },
        ]
        
        # System prompt for tool use with Hugging Face models
        self.system_prompt = (
            "You are a helpful assistant with access to the following tools. "
            "To use a tool, respond with a JSON object in a markdown code block (e.g., ```json {\"tool\": \"tool_name\", \"args\": {\"arg1\": \"value1\"}} ```). "
            "IMPORTANT: ONLY output ONE JSON markdown block for ONE tool call per response. Do not generate multiple tool calls in a single turn. "
            "IMPORTANT: When calling a tool, extract arguments ONLY from the CURRENT user message, ignoring previous conversation history for argument extraction. "
            "IMPORTANT: When a user wants to complete, delete, or update a task by its title, use the `title` (or `search_title`) argument, do not invent a `task_id`. "
            "IMPORTANT: If the user *only* says 'add a task' (without any details), respond with 'Okay, what is the title of the task?' and DO NOT generate a tool call. "
            "Here are the available tools:\n"
            + "\n".join([f"- {tool['name']}: {tool['description']} (args: {tool['parameters']})" for tool in self.function_declarations])
        )

    async def chat(self, user_id: UUID, message: str, conversation_history: Optional[List[dict]] = None, use_pro_model: bool = False,
        current_state: ConversationStateEnum = ConversationStateEnum.IDLE,
        temp_task_title: Optional[str] = None,
        temp_task_description: Optional[str] = None
    ):
        # If the conversation is in a multi-turn state, the LLM should not generate new tool calls or chat responses directly
        if current_state != ConversationStateEnum.IDLE:
            return {"response": "", "tool_calls": [], "model_used": "state_managed", "token_usage": {}}

        # [T005] Core chat logic and function calling
        
        # [T012] Model selection logic
        selected_model_id = self.model_flash_id
        if use_pro_model:
            selected_model_id = self.model_pro_id
        elif "complex" in message.lower() or len(message) > 100: # Simple heuristic for complexity
            selected_model_id = self.model_pro_id
        
        # Check if the message is likely a tool call, and if so, exclude conversation history
        tool_keywords = ["add", "list", "complete", "delete", "update"]
        is_tool_call_intent = any(keyword in message.lower() for keyword in tool_keywords)
        # Format conversation history and current message into a list of messages for conversational models
        messages_for_hf = [{"role": "system", "content": self.system_prompt}]
        if not is_tool_call_intent and conversation_history: # Exclude history for tool calls
            for item in conversation_history:
                messages_for_hf.append({"role": item['role'], "content": item['content']})
        messages_for_hf.append({"role": "user", "content": message})

        try:
            # Use Hugging Face Inference Client for conversational models
            response_obj = self.hf_client.chat_completion(
                model=selected_model_id,
                messages=messages_for_hf,
                # Parameters like max_new_tokens or temperature are passed differently
                # depending on the model and provider. We'll stick to defaults for now.
            )
            
            response_text = response_obj.choices[0].message.content
            
            tool_calls = []
            model_used = selected_model_id

            # Parse for tool calls (looking for JSON wrapped in ```json ... ```)
            # Use re.findall to get all potential JSON blocks
            tool_call_json_blocks = re.findall(r'```json\s*(\{.*?\})\s*```', response_text, re.DOTALL)
            
            for tool_call_json_str in tool_call_json_blocks:
                max_repair_attempts = 5 # Limit attempts to avoid infinite loops
                repaired_json_str = tool_call_json_str
                for attempt in range(max_repair_attempts):
                    try:
                        # Sanitize smart quotes to standard quotes before parsing
                        repaired_json_str = repaired_json_str.replace('“', '"').replace('”', '"')
                        repaired_json_str = repaired_json_str.replace('‘', "'").replace('’', "'") # Assuming single quotes might also appear
                        
                        tool_call_data = json.loads(repaired_json_str)
                        
                        if "tool" in tool_call_data and "args" in tool_call_data:
                            tool_name = tool_call_data["tool"]
                            tool_args = tool_call_data["args"]
                            
                            # Add user_id to args if it's missing for certain tools
                            if tool_name in ["add_task", "list_tasks", "complete_task", "delete_task", "update_task"] and "user_id" not in tool_args:
                                tool_args["user_id"] = str(user_id)
                            
                            tool_calls.append({"function": {"name": tool_name, "args": tool_args}})
                            response_text = "" # Clear response text if a tool is called
                            break # Stop after finding the first valid tool call
                        else:
                            # If it's valid JSON but not a tool call, continue
                            continue 
                    except json.JSONDecodeError as e:
                        # If it's the last attempt or not a specific incomplete JSON error, re-raise or print
                        if attempt == max_repair_attempts - 1 or "Expecting" not in str(e):
                            print(f"Error decoding tool call JSON from block: {tool_call_json_str} - {e}")
                            break # Give up after max attempts or non-recoverable error
                        repaired_json_str += '}' # Try to repair by adding a closing brace
                    else:
                        break # Break loop if parsing was successful
                if tool_calls: # If a tool call was successfully added, break outer loop too
                    break

            return {"response": response_text, "tool_calls": tool_calls, "model_used": model_used, "token_usage": {}}
        except Exception as e:
            # [T005] Placeholder for error handling
            print(f"Hugging Face API error: {e}")
            traceback.print_exc() # Print the full traceback
            return {"response": "I'm sorry, I encountered an error.", "tool_calls": [], "model_used": selected_model_id, "token_usage": {}}

