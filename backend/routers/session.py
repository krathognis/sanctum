import uuid
from datetime import datetime
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db import get_db
from db.crud import session as crud_session, thread as crud_thread
from db.models import ThreadEvent

router = APIRouter()


class SessionCreate(BaseModel):
    campaign_id: uuid.UUID
    location: str = ""
    party_ids: list[uuid.UUID] = []


class SessionOut(BaseModel):
    id: uuid.UUID
    campaign_id: uuid.UUID
    session_number: int
    started_at: datetime
    ended_at: datetime | None
    location: str
    scene: str
    notes: str
    xp_awarded: int
    gold_recovered: float
    party_snapshot: list

    model_config = {"from_attributes": True}


class JournalEntryIn(BaseModel):
    text: str
    tags: list[str] = []


class JournalEntryOut(BaseModel):
    id: uuid.UUID
    session_id: uuid.UUID
    text: str
    tags: list
    created_at: datetime

    model_config = {"from_attributes": True}


class EndSessionIn(BaseModel):
    xp_awarded: int = 0
    gold_recovered: float = 0.0
    notes: str = ""


class ThreadCreate(BaseModel):
    title: str
    notes: str = ""


class ThreadOut(BaseModel):
    id: uuid.UUID
    campaign_id: uuid.UUID
    title: str
    status: str
    notes: str
    created_at: datetime

    model_config = {"from_attributes": True}


# --- Sessions ---

@router.post("/", response_model=SessionOut, status_code=201)
async def start_session(body: SessionCreate, db: AsyncSession = Depends(get_db)):
    session = await crud_session.create(
        db,
        campaign_id=body.campaign_id,
        location=body.location,
        party_snapshot=[str(cid) for cid in body.party_ids],
    )
    return session


@router.get("/active", response_model=SessionOut)
async def get_active_session(campaign_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    session = await crud_session.get_active(db, campaign_id)
    if session is None:
        raise HTTPException(status_code=404, detail="No active session for this campaign")
    return session


@router.get("/{session_id}", response_model=SessionOut)
async def get_session(session_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    session = await crud_session.get(db, session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@router.get("/campaign/{campaign_id}", response_model=list[SessionOut])
async def list_sessions(campaign_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    return await crud_session.list_for_campaign(db, campaign_id)


@router.patch("/{session_id}/location")
async def update_location(session_id: uuid.UUID, location: str, db: AsyncSession = Depends(get_db)):
    s = await crud_session.update(db, session_id, {"location": location})
    if s is None:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"location": s.location}


@router.patch("/{session_id}/scene")
async def update_scene(session_id: uuid.UUID, scene: str, db: AsyncSession = Depends(get_db)):
    s = await crud_session.update(db, session_id, {"scene": scene})
    if s is None:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"scene": s.scene}


@router.post("/{session_id}/end", response_model=SessionOut)
async def end_session(session_id: uuid.UUID, body: EndSessionIn, db: AsyncSession = Depends(get_db)):
    s = await crud_session.end_session(db, session_id, xp=body.xp_awarded, gold=body.gold_recovered, notes=body.notes)
    if s is None:
        raise HTTPException(status_code=404, detail="Session not found")
    return s


# --- Journal ---

@router.post("/{session_id}/journal", response_model=JournalEntryOut, status_code=201)
async def add_journal_entry(session_id: uuid.UUID, body: JournalEntryIn, db: AsyncSession = Depends(get_db)):
    entry = await crud_session.add_journal_entry(db, session_id, body.text, body.tags)
    return entry


@router.get("/{session_id}/journal", response_model=list[JournalEntryOut])
async def get_journal(session_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    return await crud_session.get_journal(db, session_id)


# --- Threads ---

@router.post("/threads", response_model=ThreadOut, status_code=201)
async def open_thread(body: ThreadCreate, campaign_id: uuid.UUID, session_id: uuid.UUID | None = None, db: AsyncSession = Depends(get_db)):
    thread = await crud_thread.create(db, campaign_id, body.title, session_id=session_id, notes=body.notes)
    return thread


@router.get("/threads/campaign/{campaign_id}", response_model=list[ThreadOut])
async def list_threads(campaign_id: uuid.UUID, status: str | None = None, db: AsyncSession = Depends(get_db)):
    return await crud_thread.list_for_campaign(db, campaign_id, status=status)


@router.post("/threads/{thread_id}/close", response_model=ThreadOut)
async def close_thread(thread_id: uuid.UUID, session_id: uuid.UUID | None = None, db: AsyncSession = Depends(get_db)):
    thread = await crud_thread.close(db, thread_id, session_id=session_id)
    if thread is None:
        raise HTTPException(status_code=404, detail="Thread not found")
    return thread


@router.post("/threads/{thread_id}/reopen", response_model=ThreadOut)
async def reopen_thread(thread_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    thread = await crud_thread.reopen(db, thread_id)
    if thread is None:
        raise HTTPException(status_code=404, detail="Thread not found")
    return thread


# --- Thread Events ---

class ThreadEventIn(BaseModel):
    text: str
    session_id: uuid.UUID | None = None


class ThreadEventOut(BaseModel):
    id: uuid.UUID
    thread_id: uuid.UUID
    session_id: uuid.UUID | None
    text: str
    created_at: datetime

    model_config = {"from_attributes": True}


@router.post("/threads/{thread_id}/events", response_model=ThreadEventOut, status_code=201)
async def add_thread_event(thread_id: uuid.UUID, body: ThreadEventIn, db: AsyncSession = Depends(get_db)):
    event = ThreadEvent(
        id=uuid.uuid4(),
        thread_id=thread_id,
        session_id=body.session_id,
        text=body.text,
        created_at=datetime.utcnow(),
    )
    db.add(event)
    await db.commit()
    await db.refresh(event)
    return event


@router.get("/threads/{thread_id}/events", response_model=list[ThreadEventOut])
async def get_thread_events(thread_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(ThreadEvent).where(ThreadEvent.thread_id == thread_id).order_by(ThreadEvent.created_at)
    )
    return result.scalars().all()
