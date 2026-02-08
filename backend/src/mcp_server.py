# [T004] MCP server with task management tools

from typing import List, Optional, Union
from uuid import UUID
from fastapi import Depends, HTTPException, status
from sqlmodel import Session, select

from .dependencies import get_session # Import get_session
from src.models.user import User # Assuming this exists
from src.models.task import Task # Assuming this exists or will be created
from src.models.conversation import Conversation
from src.models.message import Message

# Placeholder for MCP SDK integration - actual implementation would use the SDK
# For now, these are direct FastAPI dependencies/functions
class MCPServer:
    def __init__(self, db_session: Session):
        self.db_session = db_session

    def _resolve_task_id_by_title(self, user_id: UUID, title: str) -> UUID:
        tasks = self.db_session.exec(select(Task).where(Task.user_id == user_id, Task.title == title)).all()
        if not tasks:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"No task found with title '{title}' for this user.")
        if len(tasks) > 1:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"Multiple tasks found with title '{title}'. Please provide the specific task_id.")
        return tasks[0].id

    def add_task(self, user_id: UUID, title: str, description: Optional[str] = None) -> Task:
        print(f"MCP: Adding task for user {user_id}: {title}")
        new_task = Task(user_id=user_id, title=title, description=description)
        self.db_session.add(new_task)
        self.db_session.commit()
        self.db_session.refresh(new_task)
        return new_task

    def list_tasks(self, user_id: UUID) -> List[Task]:
        print(f"MCP: Listing tasks for user {user_id}")
        tasks = self.db_session.exec(select(Task).where(Task.user_id == user_id)).all()
        return tasks

    def get_task_by_partial_id(self, user_id: UUID, partial_id: str) -> Optional[Task]:
        """
        Finds a task by a partial string match of its UUID for a specific user.
        """
        tasks = self.list_tasks(user_id)
        for task in tasks:
            if str(task.id).startswith(partial_id):
                return task
        return None

    def complete_task(self, user_id: UUID, task_id: Optional[UUID] = None, title: Optional[str] = None) -> Task:
        if not task_id and not title:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Either task_id or title must be provided.")
        if title:
            task_id = self._resolve_task_id_by_title(user_id, title)

        print(f"MCP: Completing task {task_id} for user {user_id}")
        task = self.db_session.get(Task, task_id)
        if not task or task.user_id != user_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found or not owned by user")
        
        task.is_completed = True
        self.db_session.add(task)
        self.db_session.commit()
        self.db_session.refresh(task)
        return task

    def delete_task(self, user_id: UUID, task_id: Optional[UUID] = None, title: Optional[str] = None):
        if not task_id and not title:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Either task_id or title must be provided.")
        if title:
            task_id = self._resolve_task_id_by_title(user_id, title)

        print(f"MCP: Deleting task {task_id} for user {user_id}")
        task = self.db_session.get(Task, task_id)
        if not task or task.user_id != user_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found or not owned by user")
        
        self.db_session.delete(task)
        self.db_session.commit()
        return {"status": "success", "message": f"Task {task_id} deleted."}

    def update_task(self, user_id: UUID, task_id: Optional[UUID] = None, title: Optional[str] = None, description: Optional[str] = None, is_completed: Optional[bool] = None, search_title: Optional[str] = None) -> Task:
        if not task_id and not (title or search_title):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Either task_id or a title to search by (search_title) must be provided.")
        if search_title: # Use search_title to resolve ID, and title for actual update
            task_id = self._resolve_task_id_by_title(user_id, search_title)
            
        print(f"MCP: Updating task {task_id} for user {user_id}")
        task = self.db_session.get(Task, task_id)
        if not task or task.user_id != user_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found or not owned by user")
        
        if title is not None:
            task.title = title
        if description is not None:
            task.description = description
        if is_completed is not None:
            task.is_completed = is_completed
            
        self.db_session.add(task)
        self.db_session.commit()
        self.db_session.refresh(task)
        return task

# Dependency to get an MCP Server instance
def get_mcp_server(db_session: Session = Depends(get_session)) -> MCPServer: # Correctly inject session
    return MCPServer(db_session)
