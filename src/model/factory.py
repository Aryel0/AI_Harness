from src.config.settings import Settings
from src.model.provider import ModelProvider
from src.model.adapter import HuggingFaceAdapter, OllamaAdapter, OpenAIAdapter
from src.errors.exceptions import ModelError


def create_provider(settings: Settings) -> ModelProvider:

    if settings.provider == "openai":
        return OpenAIAdapter(settings)
    if settings.provider == "huggingface":
        return HuggingFaceAdapter(settings)
    if settings.provider == "ollama":
        return OllamaAdapter(settings)

    raise ModelError(f"Unsupported provider: {settings.provider}")