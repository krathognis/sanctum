from pydantic import BaseModel, Field
from typing import Any


class NoteWrite(BaseModel):
    path: str
    content: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class NoteRead(BaseModel):
    path: str
    metadata: dict[str, Any]
    content: str


class SearchResult(BaseModel):
    path: str
    metadata: dict[str, Any]
    excerpt: str


class AILoreEntry(BaseModel):
    """AI-generated lore the player reviews before it becomes canon."""
    path: str
    content: str
    metadata: dict[str, Any] = Field(default_factory=dict)
    pending_review: bool = True
    source_prompt: str = ""
