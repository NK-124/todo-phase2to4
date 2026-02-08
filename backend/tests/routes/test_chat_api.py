# [T010] Integration tests for Chat API endpoint

import pytest
from httpx import AsyncClient
from unittest.mock import AsyncMock, MagicMock, patch
from sqlmodel import SQLModel, Session, create_engine
from backend.src.main import app
from backend.src.dependencies import get_session, get_current_user_id
from backend.src.models.user import User
from backend.src.models.conversation import Conversation, Message
from backend.src.services.gemini_service import GeminiService
from uuid import UUID, uuid4
from datetime import datetime

# Setup in-memory SQLite for testing
@pytest.fixture(name="session")
def session_fixture():
    engine = create_engine("sqlite:///:memory:")
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    SQLModel.metadata.drop_all(engine)

@pytest.fixture(name="client")
async def client_fixture(session: Session):
    def get_session_override():
        return session

    app.dependency_overrides[get_session] = get_session_override
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client
    app.dependency_overrides.clear()

@pytest.fixture
def mock_get_current_user_id():
    test_user_id = UUID("00000000-0000-0000-0000-000000000001")
    with patch("backend.src.dependencies.get_current_user_id", return_value=test_user_id):
        yield test_user_id

@pytest.fixture
def mock_gemini_service():
    mock_service = AsyncMock(spec=GeminiService)
    with patch("backend.src.api.chat.get_gemini_service", return_value=mock_service): # Patching the dependency function
        yield mock_service

@pytest.mark.asyncio
async def test_chat_endpoint_new_conversation_text_response(client: AsyncClient, session: Session, mock_get_current_user_id: UUID, mock_gemini_service: MagicMock):
    user_id = mock_get_current_user_id
    
    # Add a test user to the session
    user = User(id=user_id, email="test@example.com", password_hash="hashedpassword")
    session.add(user)
    session.commit()
    session.refresh(user)

    mock_gemini_service.chat.return_value = {
        "response": "Hello from Gemini!",
        "tool_calls": [],
        "model_used": "gemini-1.5-flash",
        "token_usage": {"prompt_tokens": 5, "completion_tokens": 3}
    }

    response = await client.post(f"/api/{user_id}/chat", json={"message_content": "Hello"})
    assert response.status_code == 200
    data = response.json()
    assert data["response"] == "Hello from Gemini!"
    assert data["conversation_id"] is not None

    # Verify conversation and messages saved
    conversation = session.get(Conversation, UUID(data["conversation_id"]))
    assert conversation is not None
    assert conversation.user_id == user_id

    messages = session.exec(select(Message).where(Message.conversation_id == conversation.id)).all()
    assert len(messages) == 2 # User message + Gemini response
    assert messages[0].role == "user"
    assert messages[1].role == "model"
    assert messages[1].model_used == "gemini-1.5-flash"

@pytest.mark.asyncio
async def test_chat_endpoint_existing_conversation_function_call(client: AsyncClient, session: Session, mock_get_current_user_id: UUID, mock_gemini_service: MagicMock):
    user_id = mock_get_current_user_id
    
    # Add a test user
    user = User(id=user_id, email="test2@example.com", password_hash="hashedpassword")
    session.add(user)
    session.commit()
    session.refresh(user)

    # Create an existing conversation
    conversation = Conversation(id=uuid4(), user_id=user_id)
    session.add(conversation)
    session.commit()
    session.refresh(conversation)

    # Add initial message
    session.add(Message(conversation_id=conversation.id, role="user", content="Initial message"))
    session.commit()

    mock_gemini_service.chat.return_value = {
        "response": "",
        "tool_calls": [{"function": {"name": "add_task", "args": {"user_id": str(user_id), "title": "Buy groceries"}}}],
        "executed_tool_outputs": [],
        "model_used": "gemini-1.5-flash"
    }

    response = await client.post(f"/api/{user_id}/chat", json={"message_content": "Add task to buy groceries", "conversation_id": str(conversation.id)})
    assert response.status_code == 200
    data = response.json()
    assert data["response"] == ""
    assert data["conversation_id"] == str(conversation.id)
    assert len(data["tool_calls"]) == 1
    assert data["tool_calls"][0]["function"]["name"] == "add_task"

    # Verify messages saved
    messages = session.exec(select(Message).where(Message.conversation_id == conversation.id)).all()
    assert len(messages) == 3 # Initial, new user message, (no model response text)
    assert messages[1].role == "user"
    assert messages[2].role == "model" # Even if empty response, a model message is saved
