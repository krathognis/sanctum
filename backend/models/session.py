from pydantic import BaseModel, Field
from datetime import datetime
from typing import Any


class SessionState(BaseModel):
    id: str
    system: str = "ose"
    session_number: int = 1
    started_at: datetime = Field(default_factory=datetime.utcnow)
    location: str = ""
    scene: str = ""
    party_ids: list[str] = Field(default_factory=list)
    active_threads: list[str] = Field(default_factory=list)
    closed_threads: list[str] = Field(default_factory=list)
    journal: list[str] = Field(default_factory=list)
    extra: dict[str, Any] = Field(default_factory=dict)


class SessionCreate(BaseModel):
    system: str = "ose"
    location: str = ""
    party_ids: list[str] = Field(default_factory=list)


class JournalEntry(BaseModel):
    text: str
    tags: list[str] = Field(default_factory=list)
