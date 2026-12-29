
from functools import lru_cache
from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    app_name: str = "Harness"
    model: str = "gpt-4o-mini"
    provider: str = "openai"

    api_key: str | None = Field(default=None, validation_alias="OPENAI_API_KEY")
    hf_token: str | None = Field(default=None, validation_alias="HF_TOKEN")
    base_url: str | None = None

    max_iterations: int = 100
    max_tool_calls: int = 50
    max_retries: int = 3
    max_tokens: int = 12000
    request_timeout: float = 30.0


    debug: bool = True

    @model_validator(mode="after")
    def validate_provider_configuration(self) -> "Settings":
        if self.provider == "openai" and not self.api_key:
            raise ValueError("OPENAI_API_KEY is required when provider is 'openai'.")
        if self.provider == "huggingface" and not self.base_url:
            raise ValueError("BASE_URL is required when provider is 'huggingface'.")
        return self

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
