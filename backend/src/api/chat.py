from typing import List, Optional
from uuid import UUID, uuid4
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlmodel import Session, select, update

from ..dependencies import get_session, get_current_user_id
from ..models.conversation import Conversation
from ..models.message import Message, ChatMessageRequest # Import ChatMessageRequest
from ..models.conversation_state import ConversationState, ConversationStateEnum # Import ConversationState
from ..services.huggingface_service import HuggingFaceService # Use HuggingFaceService
from ..mcp_server import MCPServer, get_mcp_server
import re # Added import for regular expressions

router = APIRouter()

# Dependency to get HuggingFaceService instance
def get_huggingface_service() -> HuggingFaceService:
    return HuggingFaceService()

@router.post("/{user_id}/chat", status_code=status.HTTP_200_OK)
async def chat_endpoint(
    user_id: UUID,
    request_body: ChatMessageRequest, # Use ChatMessageRequest for the body
    request: Request, # Inject the request object
    current_user_id: UUID = Depends(get_current_user_id),
    session: Session = Depends(get_session),
    huggingface_service: HuggingFaceService = Depends(get_huggingface_service), # Use huggingface_service
    mcp_server: MCPServer = Depends(get_mcp_server)
):
    # [T006] Validate user_id from path matches authenticated user_id
    if user_id != current_user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to access this user's conversations")

    conversation = None
    if request_body.conversation_id: # Access from request_body
        conversation = session.get(Conversation, request_body.conversation_id) # Access from request_body
        if not conversation or conversation.user_id != user_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found or not owned by user")
    
    # [T006] Create new conversation if not provided or found
    if not conversation:
        conversation = Conversation(user_id=user_id)
        session.add(conversation)
        session.commit()
        session.refresh(conversation)

    # --- Conversation State Management ---
    # Retrieve or create conversation state
    conversation_state = session.exec(
        select(ConversationState)
        .where(ConversationState.user_id == user_id, ConversationState.conversation_id == conversation.id)
    ).first()

    if not conversation_state:
        conversation_state = ConversationState(user_id=user_id, conversation_id=conversation.id, state=ConversationStateEnum.IDLE)
        session.add(conversation_state)
        session.commit()
        session.refresh(conversation_state)
    
    # Update timestamp
    conversation_state.updated_at = datetime.utcnow()
    session.add(conversation_state)
    session.commit()

    response_text = ""
    tool_calls = []
    llm_message_db = None
    model_used = "unknown" # Default
    executed_tool_outputs = [] # Initialize here
    should_call_llm = True # Flag to control LLM call
    
    # Handle multi-turn based on current state
    if conversation_state.state == ConversationStateEnum.IDLE and \
       request_body.message_content.lower().strip() in ["add a task", "add task", "add the task", "add it"]:
        response_text = "Okay, what is the title of the task?"
        conversation_state.state = ConversationStateEnum.AWAITING_TITLE
        session.add(conversation_state) # Save state change
        session.commit()
        should_call_llm = False
    elif conversation_state.state == ConversationStateEnum.AWAITING_TITLE:
        conversation_state.temp_task_title = request_body.message_content
        conversation_state.state = ConversationStateEnum.AWAITING_DESCRIPTION
        session.add(conversation_state) # Save state change
        session.commit()
        response_text = "Now, what is the description for this task?"
        should_call_llm = False
    elif conversation_state.state == ConversationStateEnum.AWAITING_DESCRIPTION:
        conversation_state.temp_task_description = request_body.message_content
        # Now we have title and description, execute add_task
        try:
            added_task = mcp_server.add_task(
                user_id=user_id,
                title=conversation_state.temp_task_title,
                description=conversation_state.temp_task_description
            )
            response_text = f"Task '{added_task.title}' added successfully! Do you want to mark it as complete (yes/no)?"
            conversation_state.temp_task_id_for_completion = added_task.id
            conversation_state.state = ConversationStateEnum.AWAITING_COMPLETION_CONFIRMATION
        except HTTPException as e:
            response_text = f"Failed to add task: {e.detail}"
            conversation_state.state = ConversationStateEnum.IDLE # Reset state on error
        session.add(conversation_state) # Save state change
        session.commit()
        should_call_llm = False # LLM was not called for this turn
    elif conversation_state.state == ConversationStateEnum.AWAITING_COMPLETION_CONFIRMATION:
        user_confirmation = request_body.message_content.lower()
        if user_confirmation in ["yes", "y", "true"]:
            if conversation_state.temp_task_id_for_completion:
                try:
                    completed_task = mcp_server.complete_task(
                        user_id=user_id,
                        task_id=conversation_state.temp_task_id_for_completion
                    )
                    response_text = f"Task '{completed_task.title}' marked as complete!"
                except HTTPException as e:
                    response_text = f"Failed to complete task: {e.detail}"
            else:
                response_text = "I'm sorry, I lost track of which task to complete."
        else:
            response_text = "Okay, the task remains incomplete."
        
        # Reset state and temporary data
        conversation_state.state = ConversationStateEnum.IDLE
        conversation_state.temp_task_title = None
        conversation_state.temp_task_description = None
        conversation_state.temp_task_id_for_completion = None
        session.add(conversation_state) # Save state change
        session.commit()
        should_call_llm = False # LLM was not called for this turn
    
    # New flow for updating a task
    elif conversation_state.state == ConversationStateEnum.IDLE and \
        request_body.message_content.lower().strip() in ["update task", "update the task", "update tasks", "update the tasks"]:
        response_text = "Okay, please provide the first 4 characters of the task's ID."
        conversation_state.state = ConversationStateEnum.UPDATING_TASK_AWAITING_ID
        session.add(conversation_state)
        session.commit()
        should_call_llm = False

    elif conversation_state.state == ConversationStateEnum.UPDATING_TASK_AWAITING_ID:
        partial_id = request_body.message_content.strip()
        matching_task = mcp_server.get_task_by_partial_id(user_id=user_id, partial_id=partial_id)

        if matching_task:
            conversation_state.temp_task_id_for_update = matching_task.id
            conversation_state.state = ConversationStateEnum.UPDATING_TASK_AWAITING_TITLE
            response_text = f"Found task: '{matching_task.title}'. What is the new title?"
        else:
            response_text = f"No task found with an ID starting with '{partial_id}'. Please try again."
            # Remain in the same state to allow for another attempt
        
        session.add(conversation_state)
        session.commit()
        should_call_llm = False

    elif conversation_state.state == ConversationStateEnum.UPDATING_TASK_AWAITING_TITLE:
        new_title = request_body.message_content.strip()
        conversation_state.temp_new_title = new_title
        conversation_state.state = ConversationStateEnum.UPDATING_TASK_AWAITING_DESCRIPTION
        response_text = "Got it. Now, what is the new description?"
        session.add(conversation_state)
        session.commit()
        should_call_llm = False

    elif conversation_state.state == ConversationStateEnum.UPDATING_TASK_AWAITING_DESCRIPTION:
        new_description = request_body.message_content.strip()
        try:
            updated_task = mcp_server.update_task(
                user_id=user_id,
                task_id=conversation_state.temp_task_id_for_update,
                title=conversation_state.temp_new_title,
                description=new_description
            )
            response_text = f"Task '{updated_task.title}' updated successfully!"
        except HTTPException as e:
            response_text = f"Failed to update task: {e.detail}"
        
        # Reset state and temporary data
        conversation_state.state = ConversationStateEnum.IDLE
        conversation_state.temp_task_id_for_update = None
        conversation_state.temp_new_title = None
        conversation_state.temp_new_description = None
        session.add(conversation_state)
        session.commit()
        should_call_llm = False
    
    # New flow for deleting a task
    elif conversation_state.state == ConversationStateEnum.IDLE and \
        request_body.message_content.lower().strip() in ["delete task", "delete the task", "delete tasks", "delete the tasks"]:
        response_text = "Okay, please provide the first 4 characters of the task's ID to delete."
        conversation_state.state = ConversationStateEnum.DELETING_TASK_AWAITING_ID
        session.add(conversation_state)
        session.commit()
        should_call_llm = False

    elif conversation_state.state == ConversationStateEnum.DELETING_TASK_AWAITING_ID:
        partial_id = request_body.message_content.strip()
        matching_task = mcp_server.get_task_by_partial_id(user_id=user_id, partial_id=partial_id)

        if matching_task:
            try:
                mcp_server.delete_task(user_id=user_id, task_id=matching_task.id)
                response_text = f"Task '{matching_task.title}' (ID: {str(matching_task.id)[:4]}...) deleted successfully!"
            except HTTPException as e:
                response_text = f"Failed to delete task: {e.detail}"
            
            # Reset state and temporary data
            conversation_state.state = ConversationStateEnum.IDLE
            conversation_state.temp_task_id_for_delete = None
        else:
            response_text = f"No task found with an ID starting with '{partial_id}'. Please try again or say 'cancel'."
            # Remain in the same state to allow for another attempt or cancellation
        
        session.add(conversation_state)
        session.commit()
        should_call_llm = False
    
    # This user message was always saved before state processing.
    # Now, save it after state processing to ensure it's logged correctly
    # with the appropriate response context.
    user_message_db = Message(conversation_id=conversation.id, role="user", content=request_body.message_content)
    session.add(user_message_db)
    session.commit()
    session.refresh(user_message_db)

    if should_call_llm: # Only call LLM if not handled by state machine
        # Normal LLM call and tool execution for IDLE state
        history_messages = session.exec(
            select(Message)
            .where(Message.conversation_id == conversation.id)
            .order_by(Message.created_at)
            .limit(20) # Limit to last 20 messages for context
        ).all()
        
        conversation_history = [{"role": msg.role, "content": msg.content} for msg in history_messages]

        llm_response = await huggingface_service.chat(
            user_id=user_id,
            message=request_body.message_content, # Access from request_body
            conversation_history=conversation_history,
            use_pro_model=request_body.use_pro_model # Use use_pro_model from request_body
        )

        model_used = llm_response.get("model_used", "unknown")
        response_text = llm_response.get("response", "")
        tool_calls = llm_response.get("tool_calls", [])

        if response_text and not llm_message_db: # Only save if not already saved by LLM's direct response
            llm_message_db = Message(
                conversation_id=conversation.id,
                role="model",
                content=response_text,
                model_used=model_used
            )
            session.add(llm_message_db)
            session.commit()
            session.refresh(llm_message_db)
        
        executed_tool_outputs = []
        for tool_call in tool_calls:
            tool_name = tool_call["function"]["name"]
            tool_args = tool_call["function"]["args"]
            
            mcp_server_args = {"user_id": user_id}

            if "task_id" in tool_args:
                mcp_server_args["task_id"] = tool_args["task_id"]
            elif "title" in tool_args:
                mcp_server_args["title"] = tool_args["title"]
            
            if tool_name == "update_task":
                if "search_title" in tool_args:
                    mcp_server_args["search_title"] = tool_args["search_title"]
                if "title" in tool_args:
                    mcp_server_args["title"] = tool_args["title"]
                if "description" in tool_args:
                    mcp_server_args["description"] = tool_args["description"]
                if "is_completed" in tool_args:
                    mcp_server_args["is_completed"] = tool_args["is_completed"]

            if hasattr(mcp_server, tool_name):
                try:
                    tool_output = getattr(mcp_server, tool_name)(**mcp_server_args)
                    executed_tool_outputs.append({"tool": tool_name, "output": tool_output})
                except HTTPException as e:
                    response_text = e.detail
                    break

        if not response_text and executed_tool_outputs:
            confirmation_messages = []
            for output in executed_tool_outputs:
                if output["tool"] == "add_task" and "title" in tool_args:
                    confirmation_messages.append(f"Task '{tool_args['title']}' added successfully!")
                elif output["tool"] == "list_tasks":
                    if output["output"]:
                        tasks_str = "\n".join([f"- {t.title} (ID: {t.id})" for t in output["output"]])
                        confirmation_messages.append(f"Here are your tasks:\n{tasks_str}")
                    else:
                        confirmation_messages.append("You have no tasks.")
                else:
                    confirmation_messages.append(f"Tool '{output['tool']}' executed successfully.")
            response_text = " ".join(confirmation_messages)
        
        if not response_text and tool_calls and not executed_tool_outputs:
            response_text = "I've received your request to use a tool, but I couldn't execute it or process its output."
        elif not response_text and not tool_calls:
            response_text = "I'm not sure how to respond to that."

    # Save LLM's final response if it's not already saved
    if response_text and not llm_message_db: 
        llm_message_db = Message(
            conversation_id=conversation.id,
            role="model",
            content=response_text,
            model_used=model_used
        )
        session.add(llm_message_db)
        session.commit()
        session.refresh(llm_message_db)

    # [T006] Update conversation's updated_at timestamp
    conversation.updated_at = datetime.utcnow()
    session.add(conversation)
    session.commit()

    return {
        "conversation_id": conversation.id,
        "response": response_text,
        "tool_calls": tool_calls,
        "executed_tool_outputs": executed_tool_outputs,
        "model_used": model_used
    }

@router.get("/{user_id}/conversations", response_model=List[Conversation])
async def list_conversations(
    user_id: UUID,
    current_user_id: UUID = Depends(get_current_user_id),
    session: Session = Depends(get_session)
):
    if user_id != current_user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to access this user's conversations")
    
    conversations = session.exec(
        select(Conversation)
        .where(Conversation.user_id == user_id)
        .order_by(Conversation.updated_at.desc())
    ).all()
    return conversations

@router.get("/{user_id}/conversations/{conversation_id}/messages", response_model=List[Message])
async def get_conversation_messages(
    user_id: UUID,
    conversation_id: UUID,
    current_user_id: UUID = Depends(get_current_user_id),
    session: Session = Depends(get_session)
):
    if user_id != current_user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to access this user's conversations")
    
    conversation = session.get(Conversation, conversation_id)
    if not conversation or conversation.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found or not owned by user")
    
    messages = session.exec(
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at)
    ).all()
    return messages