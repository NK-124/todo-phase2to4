from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware # Added import
from contextlib import asynccontextmanager
from typing import AsyncGenerator

# Temporarily import create_db_and_tables for initial setup
# This will be replaced by migrations later
from .database import create_db_and_tables # Changed from database to .database for relative import
from .exceptions import UnauthorizedException, ForbiddenException # Added import for custom exceptions
from .api.auth import auth_router # Added import for auth_router
from .api.tasks import tasks_router # Added import for tasks_router

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    print("Creating tables...")
    create_db_and_tables()
    yield

app = FastAPI(lifespan=lifespan)

# Added CORS middleware
origins = [
    "http://localhost:3000", # Allow frontend origin
    "http://localhost:5000", # Allow frontend origin on port 5000
    "http://todo-chat.local", # Allow frontend origin for deployed application
    "http://127.0.0.1:61857" # Allow the specific frontend dev origin from the error
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Exception handlers
@app.exception_handler(UnauthorizedException)
async def unauthorized_exception_handler(request: Request, exc: UnauthorizedException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
        headers={"WWW-Authenticate": "Bearer"},
    )

@app.exception_handler(ForbiddenException)
async def forbidden_exception_handler(request: Request, exc: ForbiddenException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )

from .api.chat import router as chat_router # Import chat_router

app.include_router(auth_router) # Include auth_router
app.include_router(tasks_router) # Include tasks_router
app.include_router(chat_router, prefix="/api/v1") # Include chat_router with prefix

@app.get("/")
async def read_root():
    return {"message": "Hello World"}