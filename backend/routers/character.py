import json
import uuid
from pathlib import Path
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Any

_XP_DATA = Path(__file__).parent.parent / "data" / "xp_tables.json"

from db import get_db
from db.crud import character as crud

router = APIRouter()


class AbilityScores(BaseModel):
    strength: int = 10
    intelligence: int = 10
    wisdom: int = 10
    dexterity: int = 10
    constitution: int = 10
    charisma: int = 10


class SavingThrows(BaseModel):
    death: int = 0
    wands: int = 0
    paralysis: int = 0
    breath: int = 0
    spells: int = 0


class CharacterCreate(BaseModel):
    campaign_id: uuid.UUID
    name: str
    character_class: str = ""
    race: str = ""
    level: int = 1
    xp: int = 0
    xp_next: int = 0
    hp_max: int = 0
    hp_current: int = 0
    ac: int = 9
    abilities: AbilityScores = Field(default_factory=AbilityScores)
    saves: SavingThrows = Field(default_factory=SavingThrows)
    gold: float = 0.0
    inventory: list[str] = Field(default_factory=list)
    spells: dict[str, Any] = Field(default_factory=dict)
    special_abilities: list[str] = Field(default_factory=list)
    is_retainer: bool = False
    retainer_of_id: uuid.UUID | None = None
    morale: int = 7
    wage: float = 0.0
    notes: str = ""
    extra: dict[str, Any] = Field(default_factory=dict)


class CharacterPatch(BaseModel):
    name: str | None = None
    level: int | None = None
    xp: int | None = None
    xp_next: int | None = None
    hp_current: int | None = None
    hp_max: int | None = None
    ac: int | None = None
    gold: float | None = None
    status: str | None = None
    notes: str | None = None
    inventory: list[str] | None = None
    extra: dict[str, Any] | None = None


class CharacterOut(BaseModel):
    id: uuid.UUID
    campaign_id: uuid.UUID
    name: str
    player: str
    character_class: str
    race: str
    level: int
    xp: int
    xp_next: int
    hp_current: int
    hp_max: int
    ac: int
    strength: int
    intelligence: int
    wisdom: int
    dexterity: int
    constitution: int
    charisma: int
    save_death: int
    save_wands: int
    save_paralysis: int
    save_breath: int
    save_spells: int
    gold: float
    inventory: list
    spells: dict
    special_abilities: list
    is_retainer: bool
    retainer_of_id: uuid.UUID | None
    morale: int
    wage: float
    status: str
    notes: str
    extra: dict

    model_config = {"from_attributes": True}


def _flatten(body: CharacterCreate) -> dict:
    data = body.model_dump(exclude={"abilities", "saves", "campaign_id"})
    data.update({
        "strength": body.abilities.strength,
        "intelligence": body.abilities.intelligence,
        "wisdom": body.abilities.wisdom,
        "dexterity": body.abilities.dexterity,
        "constitution": body.abilities.constitution,
        "charisma": body.abilities.charisma,
        "save_death": body.saves.death,
        "save_wands": body.saves.wands,
        "save_paralysis": body.saves.paralysis,
        "save_breath": body.saves.breath,
        "save_spells": body.saves.spells,
    })
    return data


@router.post("/", response_model=CharacterOut, status_code=201)
async def create_character(body: CharacterCreate, db: AsyncSession = Depends(get_db)):
    return await crud.create(db, body.campaign_id, _flatten(body))


@router.get("/campaign/{campaign_id}", response_model=list[CharacterOut])
async def list_characters(campaign_id: uuid.UUID, include_retainers: bool = True, db: AsyncSession = Depends(get_db)):
    return await crud.list_for_campaign(db, campaign_id, include_retainers=include_retainers)


@router.get("/{character_id}", response_model=CharacterOut)
async def get_character(character_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    char = await crud.get(db, character_id)
    if char is None:
        raise HTTPException(status_code=404, detail="Character not found")
    return char


@router.get("/{character_id}/retainers", response_model=list[CharacterOut])
async def get_retainers(character_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    return await crud.list_retainers(db, character_id)


@router.patch("/{character_id}", response_model=CharacterOut)
async def patch_character(character_id: uuid.UUID, body: CharacterPatch, db: AsyncSession = Depends(get_db)):
    updates = {k: v for k, v in body.model_dump().items() if v is not None}
    char = await crud.update(db, character_id, updates)
    if char is None:
        raise HTTPException(status_code=404, detail="Character not found")
    return char


@router.patch("/{character_id}/hp")
async def update_hp(character_id: uuid.UUID, current: int, db: AsyncSession = Depends(get_db)):
    char = await crud.update(db, character_id, {"hp_current": current})
    if char is None:
        raise HTTPException(status_code=404, detail="Character not found")
    return {"id": character_id, "hp_current": char.hp_current, "hp_max": char.hp_max}


@router.patch("/{character_id}/xp")
async def add_xp(character_id: uuid.UUID, amount: int, db: AsyncSession = Depends(get_db)):
    char = await crud.get(db, character_id)
    if char is None:
        raise HTTPException(status_code=404, detail="Character not found")
    updated = await crud.update(db, character_id, {"xp": char.xp + amount})
    return {"id": character_id, "xp": updated.xp, "xp_next": updated.xp_next}


@router.delete("/{character_id}", status_code=204)
async def delete_character(character_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    ok = await crud.delete(db, character_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Character not found")


class AwardXPRequest(BaseModel):
    amount: int
    system: str = "ose"
    reason: str = ""


@router.post("/{character_id}/award-xp")
async def award_xp(character_id: uuid.UUID, body: AwardXPRequest, db: AsyncSession = Depends(get_db)):
    """Award XP and detect level-up using system XP tables."""
    char = await crud.get(db, character_id)
    if char is None:
        raise HTTPException(status_code=404, detail="Character not found")

    old_level = char.level
    new_xp = char.xp + body.amount

    # Look up thresholds
    try:
        xp_data = json.loads(_XP_DATA.read_text())
    except FileNotFoundError:
        xp_data = {}
    sys_tables = xp_data.get(body.system, xp_data.get("ose", {}))
    cls_key = char.character_class.lower().replace(" ", "-") if char.character_class else "default"
    thresholds = sys_tables.get(cls_key, sys_tables.get("default", []))

    new_level = old_level
    xp_next = char.xp_next
    for i, threshold in enumerate(thresholds):
        if new_xp >= threshold:
            new_level = i + 2  # levels start at 1, thresholds are for level 2+
        else:
            xp_next = threshold
            break
    else:
        xp_next = thresholds[-1] if thresholds else 0  # at max level

    updates = {"xp": new_xp, "level": new_level, "xp_next": xp_next}
    updated = await crud.update(db, character_id, updates)

    return {
        "id": str(character_id),
        "name": char.name,
        "xp_gained": body.amount,
        "xp_total": updated.xp,
        "xp_next": updated.xp_next,
        "level": updated.level,
        "leveled_up": new_level > old_level,
        "old_level": old_level,
        "reason": body.reason,
    }
