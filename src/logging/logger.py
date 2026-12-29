import logging
from pydantic import BaseModel, Field
from datetime import datetime, timezone
from src.errors import *

logging.basicConfig(level=logging.INFO)

class LogEntry(BaseModel):
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    level: str
    session_id: str
    task_id: str
    run_id: str
    message: str
    context: dict = Field(default_factory=dict)

    model_config = {"extra": "forbid"}

    def format(self) -> str:
        """Format the log entry as a string."""
        return f"[{self.timestamp.isoformat()}] [{self.level}] [Session: {self.session_id}] [Task: {self.task_id}] [Run: {self.run_id}] {self.message} | Context: {self.context}"


def log(level: str, session_id: str, task_id: str, run_id: str, message: str, context: dict = None) -> LogEntry:
    """Create a log entry."""
    if context is None:
        context = {}
    log_entry = LogEntry(
        level=level,
        session_id=session_id,
        task_id=task_id,
        run_id=run_id,
        message=message,
        context=context
    )
    logging.info(log_entry.format())
    return log_entry
