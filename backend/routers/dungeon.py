import uuid
from typing import Optional

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from db import get_db
from db.crud import dungeon as crud

router = APIRouter()


# --- Pydantic models ---

class DungeonCreate(BaseModel):
    campaign_id: uuid.UUID
    name: str
    dungeon_type: str = "cave"
    level_range_min: int = 1
    level_range_max: int = 3
    hex_cell_id: Optional[uuid.UUID] = None
    faction_id: Optional[uuid.UUID] = None
    tags: list = []
    notes: str = ""


class DungeonPatch(BaseModel):
    name: Optional[str] = None
    dungeon_type: Optional[str] = None
    level_range_min: Optional[int] = None
    level_range_max: Optional[int] = None
    notes: Optional[str] = None


class RoomContentsOut(BaseModel):
    id: uuid.UUID
    content_type: str
    content_data: dict
    revealed: bool

    model_config = {"from_attributes": True}


class DungeonRoomOut(BaseModel):
    id: uuid.UUID
    dungeon_id: uuid.UUID
    room_number: int
    description: str
    connections: list
    width_ft: int
    length_ft: int
    light: str
    terrain: str
    explored: bool
    contents_revealed: bool
    notes: str
    contents: list[RoomContentsOut]

    model_config = {"from_attributes": True}


class DungeonOut(BaseModel):
    id: uuid.UUID
    campaign_id: uuid.UUID
    name: str
    dungeon_type: str
    level_range_min: int
    level_range_max: int
    hex_cell_id: Optional[uuid.UUID]
    faction_id: Optional[uuid.UUID]
    tags: list
    notes: str
    rooms: list[DungeonRoomOut]

    model_config = {"from_attributes": True}


class DungeonSummaryOut(BaseModel):
    id: uuid.UUID
    campaign_id: uuid.UUID
    name: str
    dungeon_type: str
    level_range_min: int
    level_range_max: int
    notes: str

    model_config = {"from_attributes": True}


class GenerateRoomsRequest(BaseModel):
    room_count: int = 8


class RoomPatch(BaseModel):
    description: Optional[str] = None
    notes: Optional[str] = None
    light: Optional[str] = None
    terrain: Optional[str] = None
    explored: Optional[bool] = None
    contents_revealed: Optional[bool] = None


# --- Endpoints ---

@router.post("/", response_model=DungeonSummaryOut, status_code=201)
async def create_dungeon(body: DungeonCreate, db: AsyncSession = Depends(get_db)):
    return await crud.create_dungeon(db, **body.model_dump())


@router.get("/campaign/{campaign_id}", response_model=list[DungeonSummaryOut])
async def list_dungeons(campaign_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    return await crud.list_dungeons(db, campaign_id)


@router.get("/{dungeon_id}", response_model=DungeonOut)
async def get_dungeon(dungeon_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    d = await crud.get_dungeon(db, dungeon_id)
    if not d:
        raise HTTPException(status_code=404, detail="Dungeon not found")
    return d


@router.delete("/{dungeon_id}", status_code=204)
async def delete_dungeon(dungeon_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    ok = await crud.delete_dungeon(db, dungeon_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Dungeon not found")


@router.post("/{dungeon_id}/generate-rooms", response_model=list[DungeonRoomOut])
async def generate_rooms(
    dungeon_id: uuid.UUID, body: GenerateRoomsRequest, db: AsyncSession = Depends(get_db)
):
    d = await crud.get_dungeon(db, dungeon_id)
    if not d:
        raise HTTPException(status_code=404, detail="Dungeon not found")
    rooms = await crud.generate_rooms(db, dungeon_id, body.room_count)
    # reload with contents (empty at this point)
    d = await crud.get_dungeon(db, dungeon_id)
    return d.rooms


@router.post("/{dungeon_id}/stock")
async def stock_dungeon(dungeon_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    d = await crud.get_dungeon(db, dungeon_id)
    if not d:
        raise HTTPException(status_code=404, detail="Dungeon not found")
    count = await crud.stock_dungeon(db, dungeon_id)
    return {"stocked": count}


@router.patch("/{dungeon_id}/rooms/{room_id}", response_model=DungeonRoomOut)
async def patch_room(
    dungeon_id: uuid.UUID, room_id: uuid.UUID,
    body: RoomPatch, db: AsyncSession = Depends(get_db)
):
    updates = {k: v for k, v in body.model_dump().items() if v is not None}
    room = await crud.update_room(db, room_id, **updates)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    return room


@router.post("/{dungeon_id}/rooms/{room_id}/toggle-explored", response_model=DungeonRoomOut)
async def toggle_explored(
    dungeon_id: uuid.UUID, room_id: uuid.UUID, db: AsyncSession = Depends(get_db)
):
    room = await crud.toggle_explored(db, room_id)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    return room


@router.post("/{dungeon_id}/rooms/{room_id}/toggle-revealed", response_model=DungeonRoomOut)
async def toggle_revealed(
    dungeon_id: uuid.UUID, room_id: uuid.UUID, db: AsyncSession = Depends(get_db)
):
    room = await crud.toggle_revealed(db, room_id)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    return room


class LocationCrafterOut(BaseModel):
    purpose: str
    focus: str
    action: str
    subject: str
    descriptor: str
    ai_description: Optional[str] = None


@router.post("/{dungeon_id}/rooms/{room_id}/location-crafter", response_model=LocationCrafterOut)
async def location_crafter(
    dungeon_id: uuid.UUID, room_id: uuid.UUID, db: AsyncSession = Depends(get_db)
):
    d = await crud.get_dungeon(db, dungeon_id)
    if not d:
        raise HTTPException(status_code=404, detail="Dungeon not found")
    room = next((r for r in d.rooms if r.id == room_id), None)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    result = await crud.location_crafter_room(db, room_id, d)
    return result
