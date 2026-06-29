"""Unit tests for the client factory and provider clients in client.py."""

import pytest
from unittest import mock

from client import get_chat_client, GeminiChatClient, OpenAIChatClient
from config import AppConfig


def test_get_chat_client_gemini() -> None:
    """Verifies that the factory returns a GeminiChatClient for Gemini provider."""
    config = AppConfig(
        provider="gemini",
        model="gemini-2.5-flash",
        gemini_api_key="test_gemini_key",
    )
    with mock.patch("client.genai.Client") as mock_genai_client:
        client = get_chat_client(config)
        assert isinstance(client, GeminiChatClient)
        mock_genai_client.assert_called_once_with(api_key="test_gemini_key")


def test_get_chat_client_openai() -> None:
    """Verifies that the factory returns an OpenAIChatClient for OpenAI provider."""
    config = AppConfig(
        provider="openai",
        model="gpt-4o",
        openai_api_key="test_openai_key",
    )
    with mock.patch("client.OpenAI") as mock_openai_client:
        client = get_chat_client(config)
        assert isinstance(client, OpenAIChatClient)
        mock_openai_client.assert_called_once_with(api_key="test_openai_key")


def test_get_chat_client_invalid_provider() -> None:
    """Verifies that an invalid provider raises ValueError."""
    config = AppConfig(
        provider="invalid_provider",  # type: ignore
        model="some-model",
    )
    with pytest.raises(ValueError, match="Unsupported provider"):
        get_chat_client(config)
