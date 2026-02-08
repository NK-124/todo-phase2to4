from typing import Annotated
from datetime import timedelta # Import timedelta

from fastapi import APIRouter, Depends, status, HTTPException, Response # Import Response
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session

from ..database import engine
from ..services.auth_service import AuthService
from ..models.user import User
from ..auth import ACCESS_TOKEN_EXPIRE_DAYS
from ..exceptions import UserNotFoundException, IncorrectPasswordException # Import new exceptions

auth_router = APIRouter(prefix="/api/v1/auth", tags=["Auth"])

# Dependency to get the database session
def get_session():
    with Session(engine) as session:
        yield session

@auth_router.post("/register", response_model=User, status_code=status.HTTP_201_CREATED)
async def register_user(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    session: Annotated[Session, Depends(get_session)]
):
    """
    Registers a new user.
    """
    auth_service = AuthService(session)
    try:
        user = auth_service.register_user(form_data.username, form_data.password)
        return user
    except HTTPException as e: # Catch UnauthorizedException from auth_service
        raise e
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred during registration."
        )

@auth_router.post("/login")
async def login_for_access_token(
    response: Response, # Inject Response object
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    session: Annotated[Session, Depends(get_session)]
):
    """
    Authenticates a user and issues an access token.
    """
    auth_service = AuthService(session)
    try:
        user = auth_service.authenticate_user(form_data.username, form_data.password)
    except UserNotFoundException:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, # Use 404 for user not found
            detail="Email not found, sign up",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except IncorrectPasswordException:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, # Use 401 for incorrect password
            detail="Password is not right",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(days=ACCESS_TOKEN_EXPIRE_DAYS)
    access_token = auth_service.create_user_access_token(user.id, expires_delta=access_token_expires) # Pass expires_delta

    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=False, # Should be True in production for HTTPS
        samesite="Lax", # Or "Strict" depending on requirements
        expires=access_token_expires.total_seconds(), # Set expiry
        path="/" # Explicitly set for root path
    )
    response.set_cookie(
        key="user_id",
        value=str(user.id), # Store user.id in a client-accessible cookie
        httponly=False, # This cookie IS accessible to client-side JS
        secure=False, # Should be True in production for HTTPS
        samesite="Lax", # Or "Strict" depending on requirements
        expires=access_token_expires.total_seconds(), # Match access token expiry
        path="/" # Explicitly set for root path
    )
    return {"message": "Login successful"} # Return a success message

@auth_router.post("/logout")
async def logout(response: Response):
    """
    Clears the HttpOnly access_token cookie to log out the user.
    """
    response.delete_cookie(key="access_token", httponly=True, secure=False, samesite="Lax") # secure=False for local dev
    response.delete_cookie(key="user_id", httponly=False, secure=False, samesite="Lax") # Clear the user_id cookie as well
    return {"message": "Logout successful"}