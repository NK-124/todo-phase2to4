import os
from datetime import datetime, timedelta
from typing import Optional
from uuid import UUID

from jose import jwt, JWTError
from passlib.context import CryptContext

from fastapi import Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer

# Environment variables
SECRET_KEY = os.getenv("BETTER_AUTH_SECRET")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_DAYS = 100 # From constitution

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# OAuth2PasswordBearer is used for extracting the token from the request
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/v1/auth/login") # This will be our login endpoint

def verify_password(plain_password, hashed_password):
    # Truncate plain_password to 72 bytes BEFORE verification
    # bcrypt has a 72-byte limit for passwords
    # Ensure encoding to bytes before truncating
    truncated_plain_password_bytes = plain_password.encode('utf-8')[:72]
    # Decode back to string for passlib.context.CryptContext.verify expects string
    truncated_plain_password_str = truncated_plain_password_bytes.decode('utf-8', errors='ignore')
    return pwd_context.verify(truncated_plain_password_str, hashed_password)

def get_password_hash(password):
    # Truncate password to 72 bytes BEFORE hashing
    # bcrypt has a 72-byte limit for passwords
    # Ensure encoding to bytes before truncating
    truncated_password_bytes = password.encode('utf-8')[:72]
    # Decode back to string for passlib.context.CryptContext.hash expects string
    truncated_password_str = truncated_password_bytes.decode('utf-8', errors='ignore')
    return pwd_context.hash(truncated_password_str)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(days=ACCESS_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def decode_access_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

async def get_current_user_id(request: Request) -> UUID:
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials - Missing access token cookie",
            headers={"WWW-Authenticate": "Bearer"},
        )
    payload = decode_access_token(token)
    user_id_str: str = payload.get("sub")
    if user_id_str is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return UUID(user_id_str)