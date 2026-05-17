import uuid
from datetime import datetime
from fastapi import APIRouter, HTTPException
from models.session import SessionState, SessionCreate, JournalEntry
from models.character import Character, CharacterCreate

router = APIRouter()

# In-memory store — replace with DB calls when persistence is wired up
_sessions: dict[str, SessionState] = {}
_characters: dict[str, Character] = {}
_active_session_id: str | None = None


@router.post("/start", response_model=SessionState)
async def start_session(req: SessionCreate):
    global _active_session_id
    session_id = str(uuid.uuid4())
    session = SessionState(
        id=session_id,
        system=req.system,
        location=req.location,
        party_ids=req.party_ids,
    )
    _sessions[session_id] = session
    _active_session_id = session_id
    return session


@router.get("/current", response_model=SessionState)
async def get_current_session():
    if _active_session_id is None or _active_session_id not in _sessions:
        raise HTTPException(status_code=404, detail="No active session")
    return _sessions[_active_session_id]


@router.patch("/current/location")
async def update_location(location: str):
    if _active_session_id is None:
        raise HTTPException(status_code=404, detail="No active session")
    _sessions[_active_session_id].location = location
    return {"location": location}


@router.patch("/current/scene")
async def update_scene(scene: str):
    if _active_session_id is None:
        raise HTTPException(status_code=404, detail="No active session")
    _sessions[_active_session_id].scene = scene
    return {"scene": scene}


@router.post("/current/journal")
async def add_journal_entry(entry: JournalEntry):
    if _active_session_id is None:
        raise HTTPException(status_code=404, detail="No active session")
    _sessions[_active_session_id].journal.append(entry.text)
    return {"status": "logged", "entry": entry.text}


@router.post("/current/threads/open")
async def open_thread(thread: str):
    if _active_session_id is None:
        raise HTTPException(status_code=404, detail="No active session")
    _sessions[_active_session_id].active_threads.append(thread)
    return {"active_threads": _sessions[_active_session_id].active_threads}


@router.post("/current/threads/close")
async def close_thread(thread: str):
    if _active_session_id is None:
        raise HTTPException(status_code=404, detail="No active session")
    session = _sessions[_active_session_id]
    if thread in session.active_threads:
        session.active_threads.remove(thread)
    session.closed_threads.append(thread)
    return {"active_threads": session.active_threads, "closed_threads": session.closed_threads}


# --- Party / Characters ---

@router.post("/party/character", response_model=Character)
async def add_character(req: CharacterCreate):
    char_id = str(uuid.uuid4())
    char = Character(id=char_id, **req.model_dump())
    _characters[char_id] = char
    if _active_session_id:
        _sessions[_active_session_id].party_ids.append(char_id)
    return char


@router.get("/party", response_model=list[Character])
async def get_party():
    if _active_session_id is None:
        return list(_characters.values())
    session = _sessions.get(_active_session_id)
    if session is None:
        return []
    return [_characters[cid] for cid in session.party_ids if cid in _characters]


@router.get("/party/{character_id}", response_model=Character)
async def get_character(character_id: str):
    char = _characters.get(character_id)
    if char is None:
        raise HTTPException(status_code=404, detail="Character not found")
    return char


@router.patch("/party/{character_id}/hp")
async def update_hp(character_id: str, current: int):
    char = _characters.get(character_id)
    if char is None:
        raise HTTPException(status_code=404, detail="Character not found")
    char.hp_current = current
    return {"id": character_id, "hp_current": current, "hp_max": char.hp_max}


@router.get("/all", response_model=list[SessionState])
async def list_sessions():
    return list(_sessions.values())
