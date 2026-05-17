import uuid
from datetime import datetime
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from db import get_db
from db.models import Faction, FactionAsset, FactionTurn

router = APIRouter()


# --- Pydantic models ---

class FactionCreate(BaseModel):
    campaign_id: uuid.UUID
    name: str
    category: str = "neutral"
    hp_max: int = 4
    income: int = 1
    tier: int = 1
    goal: str = ""
    vault_path: Optional[str] = None
    notes: str = ""


class FactionPatch(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    hp_current: Optional[int] = None
    hp_max: Optional[int] = None
    income: Optional[int] = None
    experience: Optional[int] = None
    tier: Optional[int] = None
    goal: Optional[str] = None
    vault_path: Optional[str] = None
    notes: Optional[str] = None


class AssetCreate(BaseModel):
    name: str
    asset_type: str = "wealth"
    cost: int = 1
    hp_max: int = 1
    attack_bonus: int = 0
    counter_bonus: int = 0
    location: str = ""
    notes: str = ""


class TurnCreate(BaseModel):
    action_type: str = ""
    description: str
    outcome: str = ""
    session_id: Optional[uuid.UUID] = None


# --- Faction CRUD ---

@router.post("/", status_code=201)
async def create_faction(body: FactionCreate, db: AsyncSession = Depends(get_db)):
    f = Faction(
        id=uuid.uuid4(),
        campaign_id=body.campaign_id,
        name=body.name,
        category=body.category,
        hp_current=body.hp_max,
        hp_max=body.hp_max,
        income=body.income,
        tier=body.tier,
        goal=body.goal,
        vault_path=body.vault_path,
        notes=body.notes,
    )
    db.add(f)
    await db.commit()
    await db.refresh(f)
    return _faction_out(f)


@router.get("/campaign/{campaign_id}")
async def list_factions(campaign_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Faction).where(Faction.campaign_id == campaign_id).order_by(Faction.name))
    return [_faction_out(f) for f in result.scalars()]


@router.get("/{faction_id}")
async def get_faction(faction_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    f = await db.get(Faction, faction_id)
    if not f:
        raise HTTPException(status_code=404, detail="Faction not found")
    return _faction_out(f)


@router.patch("/{faction_id}")
async def update_faction(faction_id: uuid.UUID, body: FactionPatch, db: AsyncSession = Depends(get_db)):
    f = await db.get(Faction, faction_id)
    if not f:
        raise HTTPException(status_code=404, detail="Faction not found")
    for field, val in body.model_dump(exclude_none=True).items():
        setattr(f, field, val)
    await db.commit()
    await db.refresh(f)
    return _faction_out(f)


@router.delete("/{faction_id}", status_code=204)
async def delete_faction(faction_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    f = await db.get(Faction, faction_id)
    if not f:
        raise HTTPException(status_code=404, detail="Faction not found")
    await db.delete(f)
    await db.commit()


# --- Assets ---

@router.post("/{faction_id}/assets", status_code=201)
async def add_asset(faction_id: uuid.UUID, body: AssetCreate, db: AsyncSession = Depends(get_db)):
    f = await db.get(Faction, faction_id)
    if not f:
        raise HTTPException(status_code=404, detail="Faction not found")
    a = FactionAsset(
        id=uuid.uuid4(),
        faction_id=faction_id,
        name=body.name,
        asset_type=body.asset_type,
        cost=body.cost,
        hp_current=body.hp_max,
        hp_max=body.hp_max,
        attack_bonus=body.attack_bonus,
        counter_bonus=body.counter_bonus,
        location=body.location,
        notes=body.notes,
    )
    db.add(a)
    await db.commit()
    await db.refresh(a)
    return _asset_out(a)


@router.get("/{faction_id}/assets")
async def list_assets(faction_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(FactionAsset).where(FactionAsset.faction_id == faction_id))
    return [_asset_out(a) for a in result.scalars()]


@router.patch("/assets/{asset_id}")
async def update_asset(asset_id: uuid.UUID, body: dict, db: AsyncSession = Depends(get_db)):
    a = await db.get(FactionAsset, asset_id)
    if not a:
        raise HTTPException(status_code=404, detail="Asset not found")
    allowed = {"name", "asset_type", "cost", "hp_current", "hp_max", "attack_bonus", "counter_bonus", "location", "notes"}
    for k, v in body.items():
        if k in allowed:
            setattr(a, k, v)
    await db.commit()
    await db.refresh(a)
    return _asset_out(a)


@router.delete("/assets/{asset_id}", status_code=204)
async def delete_asset(asset_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    a = await db.get(FactionAsset, asset_id)
    if not a:
        raise HTTPException(status_code=404, detail="Asset not found")
    await db.delete(a)
    await db.commit()


# --- Faction Turns ---

@router.post("/{faction_id}/turns", status_code=201)
async def log_turn(faction_id: uuid.UUID, body: TurnCreate, db: AsyncSession = Depends(get_db)):
    f = await db.get(Faction, faction_id)
    if not f:
        raise HTTPException(status_code=404, detail="Faction not found")
    t = FactionTurn(
        id=uuid.uuid4(),
        faction_id=faction_id,
        session_id=body.session_id,
        action_type=body.action_type,
        description=body.description,
        outcome=body.outcome,
        created_at=datetime.utcnow(),
    )
    db.add(t)
    await db.commit()
    await db.refresh(t)
    return _turn_out(t)


@router.get("/{faction_id}/turns")
async def list_turns(faction_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(FactionTurn).where(FactionTurn.faction_id == faction_id).order_by(FactionTurn.created_at)
    )
    return [_turn_out(t) for t in result.scalars()]


# --- Helpers ---

def _faction_out(f: Faction) -> dict:
    return {
        "id": str(f.id), "campaign_id": str(f.campaign_id), "name": f.name,
        "category": f.category, "hp_current": f.hp_current, "hp_max": f.hp_max,
        "income": f.income, "experience": f.experience, "tier": f.tier,
        "goal": f.goal, "vault_path": f.vault_path, "notes": f.notes,
        "created_at": f.created_at.isoformat(),
    }


def _asset_out(a: FactionAsset) -> dict:
    return {
        "id": str(a.id), "faction_id": str(a.faction_id), "name": a.name,
        "asset_type": a.asset_type, "cost": a.cost,
        "hp_current": a.hp_current, "hp_max": a.hp_max,
        "attack_bonus": a.attack_bonus, "counter_bonus": a.counter_bonus,
        "location": a.location, "notes": a.notes,
    }


def _turn_out(t: FactionTurn) -> dict:
    return {
        "id": str(t.id), "faction_id": str(t.faction_id),
        "session_id": str(t.session_id) if t.session_id else None,
        "action_type": t.action_type, "description": t.description,
        "outcome": t.outcome, "created_at": t.created_at.isoformat(),
    }
