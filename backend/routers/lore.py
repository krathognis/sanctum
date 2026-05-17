from fastapi import APIRouter, HTTPException
from models.lore import NoteWrite, NoteRead, SearchResult, AILoreEntry
from services.obsidian import vault
from services.ollama import ollama
from services.systems import get_system
from pydantic import BaseModel
from typing import Any

router = APIRouter()


@router.get("/notes", response_model=list[str])
async def list_notes(folder: str = ""):
    return vault.list_notes(folder)


@router.get("/notes/{path:path}", response_model=NoteRead)
async def get_note(path: str):
    note = vault.read(path)
    if note is None:
        raise HTTPException(status_code=404, detail=f"Note not found: {path}")
    return note


@router.put("/notes/{path:path}")
async def write_note(path: str, body: NoteWrite):
    vault.write(path, body.content, body.metadata)
    return {"status": "written", "path": path}


@router.get("/search", response_model=list[SearchResult])
async def search_notes(q: str, folder: str = ""):
    return vault.search(q, folder)


@router.get("/npcs")
async def list_npcs():
    return vault.list_notes("NPCs")


@router.get("/locations")
async def list_locations():
    return vault.list_notes("Locations")


@router.get("/sessions")
async def list_sessions():
    return vault.list_notes("Sessions")


class GenerateLoreRequest(BaseModel):
    prompt: str
    path: str
    system: str = "ose"
    metadata: dict[str, Any] = {}
    auto_commit: bool = False  # if False, writes with pending_review=True


@router.post("/generate", response_model=AILoreEntry)
async def generate_lore(req: GenerateLoreRequest):
    """AI generates a lore note; lands in vault as pending review unless auto_commit=True."""
    sys = get_system(req.system)
    content = await ollama.generate(req.prompt, system=sys.system_prompt())

    metadata = {**req.metadata, "pending_review": not req.auto_commit, "ai_generated": True}
    vault.write(req.path, content, metadata)

    return AILoreEntry(
        path=req.path,
        content=content,
        metadata=metadata,
        pending_review=not req.auto_commit,
        source_prompt=req.prompt,
    )


@router.post("/notes/{path:path}/approve")
async def approve_lore(path: str):
    note = vault.read(path)
    if note is None:
        raise HTTPException(status_code=404, detail=f"Note not found: {path}")
    meta = {**note["metadata"], "pending_review": False}
    vault.write(path, note["content"], meta)
    return {"status": "approved", "path": path}


@router.delete("/notes/{path:path}")
async def delete_note(path: str):
    from pathlib import Path
    full = vault._resolve(path)
    if not full.exists():
        raise HTTPException(status_code=404, detail=f"Note not found: {path}")
    full.unlink()
    return {"status": "deleted", "path": path}


@router.get("/pending")
async def list_pending():
    """Return all vault notes flagged pending_review: true."""
    results = []
    for note_path in vault.list_notes():
        note = vault.read(note_path)
        if note and note["metadata"].get("pending_review"):
            results.append({
                "path": note_path,
                "metadata": note["metadata"],
                "excerpt": note["content"][:300].strip(),
            })
    return results
