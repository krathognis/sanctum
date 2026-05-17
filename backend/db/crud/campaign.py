import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from db.models import Campaign


async def create(db: AsyncSession, name: str, system: str = "ose", description: str = "", vault_subfolder: str = "") -> Campaign:
    c = Campaign(id=uuid.uuid4(), name=name, system=system, description=description, vault_subfolder=vault_subfolder)
    db.add(c)
    await db.flush()
    return c


async def get(db: AsyncSession, campaign_id: uuid.UUID) -> Campaign | None:
    return await db.get(Campaign, campaign_id)


async def list_all(db: AsyncSession) -> list[Campaign]:
    result = await db.execute(select(Campaign).order_by(Campaign.created_at))
    return list(result.scalars())


async def delete(db: AsyncSession, campaign_id: uuid.UUID) -> bool:
    c = await db.get(Campaign, campaign_id)
    if c is None:
        return False
    await db.delete(c)
    return True
