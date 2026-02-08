# [T-DB-01] Defined Conversation SQLModel class
from typing import List, Optional
import uuid
from datetime import datetime

from sqlmodel import Field, Relationship, SQLModel

from .user import User # Import User model

class Conversation(SQLModel, table=True):
    id: Optional[uuid.UUID] = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(index=True, foreign_key="user.id") # Link to User model
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow, sa_column_kwargs={"onupdate": datetime.utcnow})

    # Relationships
    user: User = Relationship(back_populates="conversations") # Define relationship to User
    messages: List["Message"] = Relationship(back_populates="conversation")

Conversation.update_forward_refs() # Resolve forward references

