from pydantic import BaseModel, Field

from src.config.settings import get_settings


class AgentConfig(BaseModel):
    name: str
    provider: str = Field(default_factory=lambda: get_settings().provider)
    model: str = Field(default_factory=lambda: get_settings().model_name)
    max_iterations: int = Field(
        default_factory=lambda: get_settings().max_iterations
    )
    timeout: int = Field(default_factory=lambda: get_settings().request_timeout)
    system_prompt: str

    model_config = {"extra": "forbid"}
