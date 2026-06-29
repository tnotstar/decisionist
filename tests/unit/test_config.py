"""Unit tests for configuration loading and validation in config.py."""

import os
from unittest import mock
import pytest
from config import load_config


def test_load_config_gemini() -> None:
    """Tests loading config for Gemini with environment variables mocked."""
    with mock.patch.dict(os.environ, {"GEMINI_API_KEY": "test_gemini_key"}, clear=True):
        config = load_config(provider="gemini", model="gemini-2.5-flash")
        assert config.provider == "gemini"
        assert config.model == "gemini-2.5-flash"
        assert config.gemini_api_key == "test_gemini_key"
        assert config.openai_api_key is None


def test_load_config_openai() -> None:
    """Tests loading config for OpenAI with environment variables mocked."""
    with mock.patch.dict(os.environ, {"OPENAI_API_KEY": "test_openai_key"}, clear=True):
        config = load_config(provider="openai", model="gpt-4o")
        assert config.provider == "openai"
        assert config.model == "gpt-4o"
        assert config.openai_api_key == "test_openai_key"
        assert config.gemini_api_key is None


def test_load_config_default_models() -> None:
    """Tests that default models are assigned correctly when none is specified."""
    with mock.patch.dict(
        os.environ,
        {"GEMINI_API_KEY": "key1", "OPENAI_API_KEY": "key2"},
        clear=True,
    ):
        config_gemini = load_config(provider="gemini")
        assert config_gemini.model == "gemini-2.5-flash"

        config_openai = load_config(provider="openai")
        assert config_openai.model == "gpt-4o"


def test_validation_fails_missing_key() -> None:
    """Tests validation error when required API key is missing."""
    with mock.patch.dict(os.environ, {}, clear=True):
        with pytest.raises(ValueError, match="Gemini API key is required"):
            load_config(provider="gemini")

        with pytest.raises(ValueError, match="OpenAI API key is required"):
            load_config(provider="openai")
