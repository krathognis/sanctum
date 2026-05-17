import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from db.models import Character


async def create(db: AsyncSession, campaign_id: uuid.UUID, data: dict) -> Character:
    char = Character(id=uuid.uuid4(), campaign_id=campaign_id, **data)
    db.add(char)
    await db.flush()
    return char


async def get(db: AsyncSession, character_id: uuid.UUID) -> Character | None:
    return await db.get(Character, character_id)


async def list_for_campaign(db: AsyncSession, campaign_id: uuid.UUID, include_retainers: bool = True) -> list[Character]:
    q = select(Character).where(Character.campaign_id == campaign_id)
    if not include_retainers:
        q = q.where(Character.is_retainer == False)  # noqa: E712
    q = q.order_by(Character.name)
    result = await db.execute(q)
    return list(result.scalars())


async def list_retainers(db: AsyncSession, character_id: uuid.UUID) -> list[Character]:
    result = await db.execute(
        select(Character).where(Character.retainer_of_id == character_id).order_by(Character.name)
    )
    return list(result.scalars())


async def update(db: AsyncSession, character_id: uuid.UUID, data: dict) -> Character | None:
    char = await db.get(Character, character_id)
    if char is None:
        return None
    for k, v in data.items():
        if hasattr(char, k):
            setattr(char, k, v)
    await db.flush()
    return char


async def delete(db: AsyncSession, character_id: uuid.UUID) -> bool:
    char = await db.get(Character, character_id)
    if char is None:
        return False
    await db.delete(char)
    return True
