import os
import unittest
from unittest.mock import patch

from pydantic import ValidationError

from src.config.settings import Settings, get_settings


class SettingsTests(unittest.TestCase):
    def test_settings_load_values_from_environment(self):
        get_settings.cache_clear()
        self.addCleanup(get_settings.cache_clear)

        with patch.dict(
            os.environ,
            {
                "APP_NAME": "Test Harness",
                "MAX_ITERATIONS": "7",
                "DEBUG": "false",
                "OPENAI_API_KEY": "test-key",
                "REQUEST_TIMEOUT": "45",
            },
        ):
            settings = get_settings()
            self.assertIs(settings, get_settings())

        self.assertEqual(settings.app_name, "Test Harness")
        self.assertEqual(settings.max_iterations, 7)
        self.assertFalse(settings.debug)
        self.assertEqual(settings.api_key, "test-key")
        self.assertEqual(settings.request_timeout, 45)

    def test_ollama_settings_do_not_require_openai_credentials(self):
        with patch.dict(os.environ, {}, clear=True):
            settings = Settings(provider="ollama")

        self.assertIsNone(settings.api_key)

    def test_huggingface_settings_accept_optional_token(self):
        with patch.dict(
            os.environ,
            {
                "PROVIDER": "huggingface",
                "BASE_URL": "http://localhost:8000/v1",
            },
            clear=True,
        ):
            settings = Settings()

        self.assertIsNone(settings.hf_token)
        self.assertEqual(settings.base_url, "http://localhost:8000/v1")

    def test_huggingface_token_loads_from_environment(self):
        with patch.dict(
            os.environ,
            {
                "PROVIDER": "huggingface",
                "BASE_URL": "http://localhost:8000/v1",
                "HF_TOKEN": "hf-test-token",
            },
            clear=True,
        ):
            settings = Settings()

        self.assertEqual(settings.hf_token, "hf-test-token")

    def test_huggingface_requires_base_url(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ValidationError):
                Settings(provider="huggingface")

    def test_openai_requires_api_key(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ValidationError):
                Settings()
