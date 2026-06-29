"""LLM client abstractions for interacting with OpenAI and Google Gemini APIs.

This module defines the BaseChatClient protocol and provides concrete implementations
for both providers.
"""

from typing import Generator, Protocol
import structlog
from openai import OpenAI
from google import genai
from google.genai import types

from config import AppConfig

logger = structlog.get_logger(__name__)


class BaseChatClient(Protocol):
    """Protocol defining the interface for a chat client."""

    def send_message_stream(
        self,
        message: str,
        history: list[dict[str, str]],
        system_prompt: str,
    ) -> Generator[str, None, None]:
        """Sends a message with conversation history and streams the response text chunks.

        Args:
            message: The current user message to send.
            history: A list of dicts representing previous turns, e.g.:
                [{"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}]
            system_prompt: The system instruction to configure the agent's behavior.

        Returns:
            A generator that yields string chunks of the streaming response.
        """
        ...


class GeminiChatClient:
    """Chat client implementation using the Google GenAI SDK for Gemini models."""

    def __init__(self, config: AppConfig) -> None:
        """Initializes the Gemini client.

        Args:
            config: The application configuration.
        """
        self.model = config.model
        # The new Google GenAI SDK automatically reads GEMINI_API_KEY from os.environ
        # but we can explicitly pass it if needed.
        self.client = genai.Client(api_key=config.gemini_api_key)
        logger.info("initialized_gemini_client", model=self.model)

    def send_message_stream(
        self,
        message: str,
        history: list[dict[str, str]],
        system_prompt: str,
    ) -> Generator[str, None, None]:
        """Streams response from Gemini using generate_content_stream."""
        logger.info(
            "sending_gemini_request",
            model=self.model,
            history_turns=len(history),
        )

        # Build contents from history and current message
        contents: list[types.Content] = []
        for turn in history:
            role = "user" if turn["role"] == "user" else "model"
            contents.append(
                types.Content(
                    role=role,
                    parts=[types.Part.from_text(text=turn["content"])],
                )
            )

        # Append current message
        contents.append(
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=message)],
            )
        )

        gen_config = types.GenerateContentConfig(
            system_instruction=system_prompt,
        )

        try:
            response_stream = self.client.models.generate_content_stream(
                model=self.model,
                contents=contents,
                config=gen_config,
            )
            for chunk in response_stream:
                if chunk.text:
                    yield chunk.text
        except Exception as e:
            logger.error("gemini_request_failed", error=str(e))
            raise


class OpenAIChatClient:
    """Chat client implementation using the OpenAI SDK."""

    def __init__(self, config: AppConfig) -> None:
        """Initializes the OpenAI client.

        Args:
            config: The application configuration.
        """
        self.model = config.model
        self.client = OpenAI(api_key=config.openai_api_key)
        logger.info("initialized_openai_client", model=self.model)

    def send_message_stream(
        self,
        message: str,
        history: list[dict[str, str]],
        system_prompt: str,
    ) -> Generator[str, None, None]:
        """Streams response from OpenAI using client.chat.completions.create."""
        logger.info(
            "sending_openai_request",
            model=self.model,
            history_turns=len(history),
        )

        # Build messages from system prompt, history, and current message
        messages = [{"role": "system", "content": system_prompt}]
        for turn in history:
            messages.append(
                {"role": turn["role"], "content": turn["content"]}
            )
        messages.append({"role": "user", "content": message})

        try:
            response_stream = self.client.chat.completions.create(
                model=self.model,
                messages=messages,  # type: ignore
                stream=True,
            )
            for chunk in response_stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        except Exception as e:
            logger.error("openai_request_failed", error=str(e))
            raise


def get_chat_client(config: AppConfig) -> BaseChatClient:
    """Factory function to get the appropriate BaseChatClient.

    Args:
        config: The configuration object.

    Returns:
        An instance of BaseChatClient.
    """
    if config.provider == "gemini":
        return GeminiChatClient(config)
    elif config.provider == "openai":
        return OpenAIChatClient(config)
    else:
        # Fallback or invalid input guard
        raise ValueError(f"Unsupported provider: {config.provider}")
