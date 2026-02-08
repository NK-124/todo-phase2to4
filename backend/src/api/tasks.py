from typing import Annotated, List, Optional # Added Optional
from uuid import UUID

from fastapi import APIRouter, Depends, status, Body, HTTPException
from sqlmodel import Session, SQLModel # Added SQLModel

from ..database import engine
from ..services.task_service import TaskService
from ..models.task import Task
from ..models.user import User
from ..dependencies import get_current_user

# Pydantic model for task updates
class TaskUpdate(SQLModel):
    title: Optional[str] = None
    description: Optional[str] = None
    is_completed: Optional[bool] = None

# Pydantic model for toggling completion status
class TaskCompletion(SQLModel):
    is_completed: bool

tasks_router = APIRouter(prefix="/api/v1/users/{user_id}/tasks", tags=["Tasks"])

# Dependency to get the database session
def get_session():
    with Session(engine) as session:
        yield session

@tasks_router.post("/", response_model=Task, status_code=status.HTTP_201_CREATED)
async def create_task(
    user_id: UUID,
    task_data: Task, # Pydantic model for task creation
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_session)]
):
    """
    Create a new task for the current authenticated user.
    """
    # Ensure the user_id in the URL matches the authenticated user's ID
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to create tasks for this user"
        )
    
    task_service = TaskService(session)
    task = task_service.create_task(
        user_id=current_user.id,
        title=task_data.title,
        description=task_data.description
    )
    return task

@tasks_router.get("/", response_model=List[Task]) # Added List
async def get_all_tasks(
    user_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_session)]
):
    """
    Retrieve all tasks for the current authenticated user.
    """
    # Ensure the user_id in the URL matches the authenticated user's ID
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view tasks for this user"
        )
    
    task_service = TaskService(session)
    tasks = task_service.get_tasks(user_id=current_user.id)
    return tasks

@tasks_router.put("/{task_id}", response_model=Task)
async def update_task(
    user_id: UUID,
    task_id: UUID,
    task_update_data: TaskUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_session)]
):
    """
    Update a task for the current authenticated user.
    """
    # Ensure the user_id in the URL matches the authenticated user's ID
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update tasks for this user"
        )
    
    task_service = TaskService(session)
    updated_task = task_service.update_task(
        user_id=current_user.id,
        task_id=task_id,
        title=task_update_data.title,
        description=task_update_data.description,
        is_completed=task_update_data.is_completed
    )
    
    if not updated_task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    
    return updated_task

@tasks_router.patch("/{task_id}/complete", response_model=Task)
async def toggle_task_completion(
    user_id: UUID,
    task_id: UUID,
    task_completion_data: TaskCompletion,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_session)]
):
    """
    Toggle the completion status of a task for the current authenticated user.
    """
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to modify tasks for this user"
        )
    
    task_service = TaskService(session)
    updated_task = task_service.toggle_complete_task(
        user_id=current_user.id,
        task_id=task_id,
        is_completed=task_completion_data.is_completed
    )
    
    if not updated_task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    
    return updated_task

@tasks_router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    user_id: UUID,
    task_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_session)]
):
    """
    Delete a task for the current authenticated user.
    """
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete tasks for this user"
        )
    
    task_service = TaskService(session)
    if not task_service.delete_task(user_id=current_user.id, task_id=task_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    
    return {"message": "Task deleted successfully"}

@tasks_router.patch("/{task_id}/complete", response_model=Task)
async def toggle_task_completion(
    user_id: UUID,
    task_id: UUID,
    task_completion_data: TaskCompletion,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_session)]
):
    """
    Toggle the completion status of a task for the current authenticated user.
    """
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to modify tasks for this user"
        )
    
    task_service = TaskService(session)
    updated_task = task_service.toggle_complete_task(
        user_id=current_user.id,
        task_id=task_id,
        is_completed=task_completion_data.is_completed
    )
    
    if not updated_task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    
    return updated_task