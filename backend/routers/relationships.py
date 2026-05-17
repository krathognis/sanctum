import uuid
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from db import get_db
from db.models import NPCRelationship

router = APIRouter()

TYPES = {"ally", "enemy", "neutral", "family", "employer", "rival", "contact", "unknown"}


class RelCreate(BaseModel):
    campaign_id: uuid.UUID
    from_path: str
    to_path: str
    relationship_type: str = "neutral"
    strength: int = 0   # -3 to +3
    notes: str = ""


class RelPatch(BaseModel):
    relationship_type: Optional[str] = None
    strength: Optional[int] = None
    notes: Optional[str] = None


@router.post("/", status_code=201)
async def create_relationship(body: RelCreate, db: AsyncSession = Depends(get_db)):
    rel = NPCRelationship(
        id=uuid.uuid4(),
        campaign_id=body.campaign_id,
        from_path=body.from_path,
        to_path=body.to_path,
        relationship_type=body.relationship_type,
        strength=max(-3, min(3, body.strength)),
        notes=body.notes,
    )
    db.add(rel)
    await db.commit()
    await db.refresh(rel)
    return _out(rel)


@router.get("/campaign/{campaign_id}")
async def list_relationships(campaign_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(NPCRelationship).where(NPCRelationship.campaign_id == campaign_id)
    )
    return [_out(r) for r in result.scalars()]


@router.get("/campaign/{campaign_id}/npc")
async def get_npc_relationships(campaign_id: uuid.UUID, path: str, db: AsyncSession = Depends(get_db)):
    """Return all relationships involving a specific NPC vault path."""
    result = await db.execute(
        select(NPCRelationship).where(
            NPCRelationship.campaign_id == campaign_id,
            (NPCRelationship.from_path == path) | (NPCRelationship.to_path == path)
        )
    )
    return [_out(r) for r in result.scalars()]


@router.patch("/{rel_id}")
async def update_relationship(rel_id: uuid.UUID, body: RelPatch, db: AsyncSession = Depends(get_db)):
    rel = await db.get(NPCRelationship, rel_id)
    if not rel:
        raise HTTPException(status_code=404, detail="Relationship not found")
    for field, val in body.model_dump(exclude_none=True).items():
        if field == "strength":
            val = max(-3, min(3, val))
        setattr(rel, field, val)
    await db.commit()
    await db.refresh(rel)
    return _out(rel)


@router.delete("/{rel_id}", status_code=204)
async def delete_relationship(rel_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    rel = await db.get(NPCRelationship, rel_id)
    if not rel:
        raise HTTPException(status_code=404, detail="Relationship not found")
    await db.delete(rel)
    await db.commit()


def _out(r: NPCRelationship) -> dict:
    return {
        "id": str(r.id),
        "campaign_id": str(r.campaign_id),
        "from_path": r.from_path,
        "to_path": r.to_path,
        "relationship_type": r.relationship_type,
        "strength": r.strength,
        "notes": r.notes,
        "created_at": r.created_at.isoformat(),
    }
