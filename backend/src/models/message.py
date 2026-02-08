# [T-DB-01] Defined Message SQLModel class
from typing import Optional
import uuid
from datetime import datetime

from sqlmodel import Field, Relationship, SQLModel
from pydantic import BaseModel # Import BaseModel

# Pydantic model for incoming chat messages
class ChatMessageRequest(BaseModel):
    message_content: str
    conversation_id: Optional[uuid.UUID] = None
    use_pro_model: bool = False

class Message(SQLModel, table=True):
    id: Optional[uuid.UUID] = Field(default_factory=uuid.uuid4, primary_key=True)
    conversation_id: uuid.UUID = Field(foreign_key="conversation.id")
    role: str # e.g., "user", "model"
    content: str
    model_used: Optional[str] = None # e.g., "gemini-1.5-flash", "gemini-1.5-pro"
    created_at: datetime = Field(default_factory=datetime.utcnow)

    conversation: "Conversation" = Relationship(back_populates="messages")

Message.update_forward_refs() # Resolve forward references