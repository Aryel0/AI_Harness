import unittest
from unittest.mock import patch

from src.config.settings import Settings
from src.errors.exceptions import ModelError
from src.model.factory import create_provider


class FactoryTests(unittest.TestCase):
    def test_known_providers_receive_settings(self):
        cases = [
            ("openai", "src.model.factory.OpenAIAdapter"),
            ("huggingface", "src.model.factory.HuggingFaceAdapter"),
            ("ollama", "src.model.factory.OllamaAdapter"),
        ]
        for provider_name, adapter_path in cases:
            with self.subTest(provider=provider_name):
                settings_values = {"provider": provider_name}
                if provider_name == "openai":
                    settings_values["OPENAI_API_KEY"] = "test-key"
                elif provider_name == "huggingface":
                    settings_values["base_url"] = "http://localhost:8000/v1"
                settings = Settings(**settings_values)

                with patch(adapter_path) as adapter_class:
                    provider = create_provider(settings)

                self.assertIs(provider, adapter_class.return_value)
                adapter_class.assert_called_once_with(settings)

    def test_unknown_provider_raises_model_error(self):
        settings = Settings(provider="unknown")

        with self.assertRaises(ModelError):
            create_provider(settings)
