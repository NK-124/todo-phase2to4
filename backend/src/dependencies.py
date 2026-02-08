from typing import Annotated
from uuid import UUID

from fastapi import Depends
from sqlmodel import Session

from .auth import get_current_user_id
from .database import engine
from .models.user import User
from .exceptions import UnauthorizedException # Import the custom exception

def get_session():
    with Session(engine) as session:
        yield session

async def get_current_user(
    user_id: Annotated[UUID, Depends(get_current_user_id)],
    session: Annotated[Session, Depends(get_session)]
) -> User:
    """
    Dependency to get the current authenticated user from the database.
    """
    user = session.get(User, user_id)
    if not user:
        raise UnauthorizedException(detail="User not found")
    return user