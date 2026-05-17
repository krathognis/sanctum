import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from db.models import Thread


async def create(db: AsyncSession, campaign_id: uuid.UUID, title: str, session_id: uuid.UUID | None = None, notes: str = "") -> Thread:
    thread = Thread(
        id=uuid.uuid4(),
        campaign_id=campaign_id,
        title=title,
        status="open",
        opened_in_session_id=session_id,
        notes=notes,
    )
    db.add(thread)
    await db.flush()
    return thread


async def get(db: AsyncSession, thread_id: uuid.UUID) -> Thread | None:
    return await db.get(Thread, thread_id)


async def list_for_campaign(db: AsyncSession, campaign_id: uuid.UUID, status: str | None = None) -> list[Thread]:
    q = select(Thread).where(Thread.campaign_id == campaign_id)
    if status:
        q = q.where(Thread.status == status)
    q = q.order_by(Thread.created_at)
    result = await db.execute(q)
    return list(result.scalars())


async def close(db: AsyncSession, thread_id: uuid.UUID, session_id: uuid.UUID | None = None) -> Thread | None:
    thread = await db.get(Thread, thread_id)
    if thread is None:
        return None
    thread.status = "closed"
    thread.closed_in_session_id = session_id
    await db.flush()
    return thread


async def reopen(db: AsyncSession, thread_id: uuid.UUID) -> Thread | None:
    thread = await db.get(Thread, thread_id)
    if thread is None:
        return None
    thread.status = "open"
    thread.closed_in_session_id = None
    await db.flush()
    return thread
