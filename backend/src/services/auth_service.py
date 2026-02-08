from datetime import timedelta
from typing import Optional
from uuid import UUID

from sqlmodel import Session, select

from ..database import engine
from ..models.user import User
from ..auth import get_password_hash, verify_password, create_access_token
from ..exceptions import UnauthorizedException, UserNotFoundException, IncorrectPasswordException # Import new exceptions


class AuthService:
    def __init__(self, session: Session):
        self.session = session

    def register_user(self, email: str, password: str) -> User:
        # Check if user already exists
        existing_user = self.session.exec(select(User).where(User.email == email)).first()
        if existing_user:
            raise UnauthorizedException(detail="Email already registered")

        hashed_password = get_password_hash(password)
        user = User(email=email, password_hash=hashed_password)
        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)
        return user

    def authenticate_user(self, email: str, password: str) -> User: # Changed return type to User as it will always return a User or raise an exception
        user = self.session.exec(select(User).where(User.email == email)).first()
        if not user:
            raise UserNotFoundException(detail="Email not found") # Raise specific exception for user not found

        if not verify_password(password, user.password_hash):
            raise IncorrectPasswordException(detail="Incorrect password") # Raise specific exception for incorrect password
            
        return user

    def create_user_access_token(self, user_id: UUID, expires_delta: Optional[timedelta] = None) -> str:
        access_token = create_access_token(
            data={"sub": str(user_id)}, expires_delta=expires_delta
        )
        return access_token