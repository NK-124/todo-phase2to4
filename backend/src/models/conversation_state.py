from typing import Optional
from uuid import UUID, uuid4
from datetime import datetime

from sqlmodel import Field, SQLModel, Relationship
from enum import Enum

class ConversationStateEnum(str, Enum):
    IDLE = "idle"
    AWAITING_TITLE = "awaiting_title"
    AWAITING_DESCRIPTION = "awaiting_description"
    AWAITING_COMPLETION_CONFIRMATION = "awaiting_completion_confirmation"
    UPDATING_TASK_AWAITING_ID = "updating_task_awaiting_id"
    UPDATING_TASK_AWAITING_TITLE = "updating_task_awaiting_title"
    UPDATING_TASK_AWAITING_DESCRIPTION = "updating_task_awaiting_description"
    DELETING_TASK_AWAITING_ID = "deleting_task_awaiting_id"

class ConversationState(SQLModel, table=True):
    id: Optional[UUID] = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(index=True, foreign_key="user.id")
    conversation_id: UUID = Field(index=True, foreign_key="conversation.id") # Link to the current conversation
    state: ConversationStateEnum = Field(default=ConversationStateEnum.IDLE)
    
    # Temporary storage for multi-turn task data
    temp_task_title: Optional[str] = None
    temp_task_description: Optional[str] = None
    temp_task_id_for_completion: Optional[UUID] = None # For complete/delete/update confirmation
    temp_task_id_for_update: Optional[UUID] = None # New: Stores the UUID of the task being updated
    temp_partial_task_id: Optional[str] = None # New: Stores the partial ID provided by the user
    temp_new_title: Optional[str] = None # New: Stores the new title during the update flow
    temp_new_description: Optional[str] = None # New: Stores the new description during the update flow
    temp_task_id_for_delete: Optional[UUID] = None # New: Stores the UUID of the task being deleted


    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Optional: Define relationships if necessary
    # user: User = Relationship(back_populates="conversation_states")
    # conversation: Conversation = Relationship(back_populates="conversation_state")

