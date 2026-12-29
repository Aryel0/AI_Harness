from uuid import uuid4
from pydantic import BaseModel, Field
from enum import Enum
from typing import List, Optional
from datetime import datetime, timezone

class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELED = "canceled"


class Task(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    session_id: str
    user_input: str
    status: TaskStatus = TaskStatus.PENDING
    result: Optional[str] = None
    error: Optional[str] = None
    iterations: int = 0
    tool_calls: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    model_config = {"extra": "forbid"}