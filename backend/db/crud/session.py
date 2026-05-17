import uuid
from datetime import datetime
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from db.models import GameSession, JournalEntry


async def create(db: AsyncSession, campaign_id: uuid.UUID, location: str = "", party_snapshot: list | None = None) -> GameSession:
    # Auto-increment session number within the campaign
    result = await db.execute(
        select(func.max(GameSession.session_number)).where(GameSession.campaign_id == campaign_id)
    )
    max_num = result.scalar() or 0

    session = GameSession(
        id=uuid.uuid4(),
        campaign_id=campaign_id,
        session_number=max_num + 1,
        location=location,
        party_snapshot=party_snapshot or [],
    )
    db.add(session)
    await db.flush()
    return session


async def get(db: AsyncSession, session_id: uuid.UUID) -> GameSession | None:
    return await db.get(GameSession, session_id)


async def get_latest(db: AsyncSession, campaign_id: uuid.UUID) -> GameSession | None:
    result = await db.execute(
        select(GameSession)
        .where(GameSession.campaign_id == campaign_id)
        .order_by(GameSession.session_number.desc())
        .limit(1)
    )
    return result.scalar_one_or_none()


async def get_active(db: AsyncSession, campaign_id: uuid.UUID) -> GameSession | None:
    """Returns the most recent unended session."""
    result = await db.execute(
        select(GameSession)
        .where(GameSession.campaign_id == campaign_id, GameSession.ended_at == None)  # noqa: E711
        .order_by(GameSession.session_number.desc())
        .limit(1)
    )
    return result.scalar_one_or_none()


async def list_for_campaign(db: AsyncSession, campaign_id: uuid.UUID) -> list[GameSession]:
    result = await db.execute(
        select(GameSession).where(GameSession.campaign_id == campaign_id).order_by(GameSession.session_number)
    )
    return list(result.scalars())


async def end_session(db: AsyncSession, session_id: uuid.UUID, xp: int = 0, gold: float = 0.0, notes: str = "") -> GameSession | None:
    session = await db.get(GameSession, session_id)
    if session is None:
        return None
    session.ended_at = datetime.utcnow()
    session.xp_awarded = xp
    session.gold_recovered = gold
    if notes:
        session.notes = notes
    await db.flush()
    return session


async def update(db: AsyncSession, session_id: uuid.UUID, data: dict) -> GameSession | None:
    session = await db.get(GameSession, session_id)
    if session is None:
        return None
    for k, v in data.items():
        if hasattr(session, k):
            setattr(session, k, v)
    await db.flush()
    return session


async def add_journal_entry(db: AsyncSession, session_id: uuid.UUID, text: str, tags: list | None = None) -> JournalEntry:
    entry = JournalEntry(id=uuid.uuid4(), session_id=session_id, text=text, tags=tags or [])
    db.add(entry)
    await db.flush()
    return entry


async def get_journal(db: AsyncSession, session_id: uuid.UUID) -> list[JournalEntry]:
    result = await db.execute(
        select(JournalEntry).where(JournalEntry.session_id == session_id).order_by(JournalEntry.created_at)
    )
    return list(result.scalars())
