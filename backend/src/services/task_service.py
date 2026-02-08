from typing import List, Optional
from uuid import UUID
from datetime import datetime # Added import for datetime

from sqlmodel import Session, select

from ..models.task import Task
from ..models.user import User

class TaskService:
    def __init__(self, session: Session):
        self.session = session

    def create_task(self, user_id: UUID, title: str, description: Optional[str]) -> Task:
        task = Task(user_id=user_id, title=title, description=description)
        self.session.add(task)
        self.session.commit()
        self.session.refresh(task)
        return task

    def get_tasks(self, user_id: UUID) -> List[Task]:
        tasks = self.session.exec(
            select(Task).where(Task.user_id == user_id)
        ).all()
        return tasks

    def get_task_by_partial_id(self, user_id: UUID, partial_id: str) -> Optional[Task]:
        """
        Finds a task by a partial string match of its UUID for a specific user.
        """
        tasks = self.get_tasks(user_id)
        for task in tasks:
            if str(task.id).startswith(partial_id):
                return task
        return None

    def update_task(self, user_id: UUID, task_id: UUID, title: Optional[str], description: Optional[str], is_completed: Optional[bool]) -> Optional[Task]:
        task = self.session.exec(select(Task).where(Task.id == task_id, Task.user_id == user_id)).first()
        if not task:
            return None
        
        if title is not None:
            task.title = title
        if description is not None:
            task.description = description
        if is_completed is not None:
            task.is_completed = is_completed
        
        task.updated_at = datetime.utcnow()
        self.session.add(task)
        self.session.commit()
        self.session.refresh(task)
        return task

    def toggle_complete_task(self, user_id: UUID, task_id: UUID, is_completed: bool) -> Optional[Task]:
        task = self.session.exec(select(Task).where(Task.id == task_id, Task.user_id == user_id)).first()
        if not task:
            return None
        
        task.is_completed = is_completed
        task.updated_at = datetime.utcnow()
        self.session.add(task)
        self.session.commit()
        self.session.refresh(task)
        return task

    def delete_task(self, user_id: UUID, task_id: UUID) -> bool:
        task = self.session.exec(select(Task).where(Task.id == task_id, Task.user_id == user_id)).first()
        if not task:
            return False
        
        self.session.delete(task)
        self.session.commit()
        return True