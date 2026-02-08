# [T010] Unit tests for GeminiService

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import UUID
from backend.src.services.gemini_service import GeminiService
from backend.src.config import Settings, get_settings

# Mock settings for testing
@pytest.fixture(name="settings")
def settings_fixture():
    return Settings(GEMINI_API_KEY="test-api-key", DATABASE_URL="sqlite:///./test.db", BETTER_AUTH_SECRET="test-secret")

# Mock get_settings to return our test settings
@pytest.fixture(autouse=True)
def override_get_settings(settings: Settings):
    with patch('backend.src.services.gemini_service.get_settings', return_value=settings):
        yield

@pytest.fixture(name="gemini_service")
def gemini_service_fixture():
    return GeminiService()

@pytest.mark.asyncio
async def test_gemini_service_chat_text_response(gemini_service: GeminiService):
    mock_generate_content_async = AsyncMock()
    mock_generate_content_async.return_value = MagicMock(
        text="Hello from Gemini!",
        candidates=[MagicMock(content=MagicMock(parts=[MagicMock(text="Hello from Gemini!")]))]
    )

    with patch('google.generativeai.GenerativeModel.generate_content_async', new=mock_generate_content_async):
        user_id = UUID("00000000-0000-0000-0000-000000000001")
        message = "Hi Gemini"
        
        response = await gemini_service.chat(user_id, message)

        assert response["response"] == "Hello from Gemini!"
        assert response["tool_calls"] == []
        assert response["model_used"] == "gemini-1.5-flash" # Default model
        mock_generate_content_async.assert_called_once()

@pytest.mark.asyncio
async def test_gemini_service_chat_function_call(gemini_service: GeminiService):
    mock_function_call = MagicMock(
        function_call=MagicMock(
            name="add_task",
            args={"user_id": "00000000-0000-0000-0000-000000000001", "title": "Buy groceries"}
        )
    )
    mock_generate_content_async = AsyncMock()
    mock_generate_content_async.return_value = MagicMock(
        text="",
        candidates=[MagicMock(content=MagicMock(parts=[mock_function_call]))]
    )

    with patch('google.generativeai.GenerativeModel.generate_content_async', new=mock_generate_content_async):
        user_id = UUID("00000000-0000-0000-0000-000000000001")
        message = "Add task to buy groceries"
        
        response = await gemini_service.chat(user_id, message)

        assert response["response"] == ""
        assert len(response["tool_calls"]) == 1
        assert response["tool_calls"][0].function.name == "add_task"
        assert response["tool_calls"][0].function.args["title"] == "Buy groceries"
        assert response["model_used"] == "gemini-1.5-flash"
        mock_generate_content_async.assert_called_once()
