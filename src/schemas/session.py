from uuid import uuid4
from pydantic import BaseModel, Field
from datetime import datetime, timezone
from typing import Any


class Session(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    agent: dict[str, Any]
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    last_updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    metadata: dict[str, Any] = Field(default_factory=dict)

    model_config = {"extra": "forbid"}