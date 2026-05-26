import uuid
import random
import json
import os
from typing import Optional

from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from db.models import Dungeon, DungeonRoom, RoomContents

# Load OSE tables once at import time
_TABLES_PATH = os.path.join(os.path.dirname(__file__), "../../data/tables/ose.json")
with open(_TABLES_PATH) as _f:
    _OSE = json.load(_f)["tables"]

_WANDERING = {
    "1_2": _OSE["wandering_dungeon_1_2"]["d12"],
    "3_4": _OSE["wandering_dungeon_3_4"]["d12"],
    "5_6": _OSE["wandering_dungeon_5_6"]["d12"],
    "7_plus": _OSE["wandering_dungeon_7_plus"]["d10"],
}
_TRAPS = _OSE["dungeon_traps"]["d10"]


def _monster_table(level_min: int, level_max: int) -> list[str]:
    avg = (level_min + level_max) / 2
    if avg <= 2:
        return _WANDERING["1_2"]
    elif avg <= 4:
        return _WANDERING["3_4"]
    elif avg <= 6:
        return _WANDERING["5_6"]
    return _WANDERING["7_plus"]


def _roll_rooms(room_count: int) -> list[dict]:
    """Generate a simple connected room graph."""
    sizes = ["small", "medium", "medium", "large"]
    size_ranges = {
        "small":  (10, 20),
        "medium": (20, 40),
        "large":  (40, 60),
    }
    rooms = []
    for i in range(1, room_count + 1):
        sz = random.choice(sizes)
        w_base, w_max = size_ranges[sz]
        l_base, l_max = size_ranges[sz]
        rooms.append({
            "room_number": i,
            "width_ft":  random.randrange(w_base, w_max + 1, 10),
            "length_ft": random.randrange(l_base, l_max + 1, 10),
            "light":     random.choice(["none", "none", "none", "dim"]),
            "terrain":   "stone",
            "description": "",
            "connections": [],
        })

    # Build spanning tree so every room is reachable from room 1
    connected = {1}
    unconnected = set(range(2, room_count + 1))
    while unconnected:
        from_n = random.choice(list(connected))
        to_n   = random.choice(list(unconnected))
        rooms[from_n - 1]["connections"].append(to_n)
        rooms[to_n - 1]["connections"].append(from_n)
        connected.add(to_n)
        unconnected.discard(to_n)

    # Add 1-2 loop connections for variety
    extra = max(1, room_count // 6)
    attempts = 0
    added = 0
    while added < extra and attempts < 20:
        a = random.randint(1, room_count)
        b = random.randint(1, room_count)
        if a != b and b not in rooms[a - 1]["connections"]:
            rooms[a - 1]["connections"].append(b)
            rooms[b - 1]["connections"].append(a)
            added += 1
        attempts += 1

    return rooms


def _stock_room(level_min: int, level_max: int) -> dict:
    """Roll OSE dungeon stocking for one room. Returns {content_type, content_data}."""
    roll = random.randint(1, 6)
    monsters = _monster_table(level_min, level_max)

    if roll == 1:
        return {
            "content_type": "monster",
            "content_data": {"description": random.choice(monsters), "has_treasure": False},
        }
    elif roll == 2:
        return {
            "content_type": "monster",
            "content_data": {
                "description": random.choice(monsters),
                "has_treasure": True,
                "treasure": _roll_treasure(level_min, level_max),
            },
        }
    elif roll in (3, 4):
        trap = random.choice(_TRAPS)
        return {
            "content_type": "trap",
            "content_data": {"description": trap, "has_treasure": random.randint(1, 6) == 1},
        }
    elif roll == 5:
        return {"content_type": "empty", "content_data": {}}
    else:  # 6
        has_t = random.randint(1, 6) <= 3
        data: dict = {}
        if has_t:
            data = {"treasure": _roll_treasure(level_min, level_max)}
        return {"content_type": "empty", "content_data": data}


def _roll_treasure(level_min: int, level_max: int) -> str:
    avg = (level_min + level_max) // 2
    coins = random.randint(avg, avg * 10) * 10
    return f"{coins} gp"


# --- Async CRUD ---

async def create_dungeon(
    db: AsyncSession,
    campaign_id: uuid.UUID,
    name: str,
    dungeon_type: str = "cave",
    level_range_min: int = 1,
    level_range_max: int = 3,
    hex_cell_id: Optional[uuid.UUID] = None,
    faction_id: Optional[uuid.UUID] = None,
    tags: Optional[list] = None,
    notes: str = "",
) -> Dungeon:
    d = Dungeon(
        id=uuid.uuid4(),
        campaign_id=campaign_id,
        name=name,
        dungeon_type=dungeon_type,
        level_range_min=level_range_min,
        level_range_max=level_range_max,
        hex_cell_id=hex_cell_id,
        faction_id=faction_id,
        tags=tags or [],
        notes=notes,
    )
    db.add(d)
    await db.flush()
    return d


async def list_dungeons(db: AsyncSession, campaign_id: uuid.UUID) -> list[Dungeon]:
    q = select(Dungeon).where(Dungeon.campaign_id == campaign_id).order_by(Dungeon.created_at)
    res = await db.execute(q)
    return list(res.scalars().all())


async def get_dungeon(db: AsyncSession, dungeon_id: uuid.UUID) -> Optional[Dungeon]:
    q = (
        select(Dungeon)
        .where(Dungeon.id == dungeon_id)
        .options(
            selectinload(Dungeon.rooms).selectinload(DungeonRoom.contents)
        )
    )
    res = await db.execute(q)
    return res.scalar_one_or_none()


async def generate_rooms(db: AsyncSession, dungeon_id: uuid.UUID, room_count: int) -> list[DungeonRoom]:
    # Delete existing rooms (cascade removes contents)
    await db.execute(delete(DungeonRoom).where(DungeonRoom.dungeon_id == dungeon_id))

    room_dicts = _roll_rooms(max(3, min(30, room_count)))
    created = []
    for rd in room_dicts:
        room = DungeonRoom(
            id=uuid.uuid4(),
            dungeon_id=dungeon_id,
            room_number=rd["room_number"],
            width_ft=rd["width_ft"],
            length_ft=rd["length_ft"],
            light=rd["light"],
            terrain=rd["terrain"],
            description=rd["description"],
            connections=rd["connections"],
        )
        db.add(room)
        created.append(room)
    await db.flush()
    return created


async def stock_dungeon(db: AsyncSession, dungeon_id: uuid.UUID) -> int:
    dungeon = await get_dungeon(db, dungeon_id)
    if not dungeon:
        return 0

    stocked = 0
    for room in dungeon.rooms:
        if room.contents:
            continue  # already stocked
        result = _stock_room(dungeon.level_range_min, dungeon.level_range_max)
        rc = RoomContents(
            id=uuid.uuid4(),
            room_id=room.id,
            content_type=result["content_type"],
            content_data=result["content_data"],
            revealed=False,
        )
        db.add(rc)
        stocked += 1

    await db.flush()
    return stocked


async def update_room(db: AsyncSession, room_id: uuid.UUID, **kwargs) -> Optional[DungeonRoom]:
    q = select(DungeonRoom).where(DungeonRoom.id == room_id).options(selectinload(DungeonRoom.contents))
    res = await db.execute(q)
    room = res.scalar_one_or_none()
    if not room:
        return None
    for k, v in kwargs.items():
        if hasattr(room, k):
            setattr(room, k, v)
    await db.flush()
    return room


async def toggle_explored(db: AsyncSession, room_id: uuid.UUID) -> Optional[DungeonRoom]:
    q = select(DungeonRoom).where(DungeonRoom.id == room_id).options(selectinload(DungeonRoom.contents))
    res = await db.execute(q)
    room = res.scalar_one_or_none()
    if not room:
        return None
    room.explored = not room.explored
    await db.flush()
    return room


async def toggle_revealed(db: AsyncSession, room_id: uuid.UUID) -> Optional[DungeonRoom]:
    q = (
        select(DungeonRoom)
        .where(DungeonRoom.id == room_id)
        .options(selectinload(DungeonRoom.contents))
    )
    res = await db.execute(q)
    room = res.scalar_one_or_none()
    if not room:
        return None
    room.contents_revealed = not room.contents_revealed
    for c in room.contents:
        c.revealed = room.contents_revealed
    await db.flush()
    return room


_LC_PATH = os.path.join(os.path.dirname(__file__), "../../data/tables/location_crafter.json")
with open(_LC_PATH) as _lcf:
    _LC = json.load(_lcf)


async def location_crafter_room(db: AsyncSession, room_id: uuid.UUID, dungeon) -> dict:
    purpose = random.choice(_LC["purpose"])
    focus = random.choice(_LC["focus"])
    action = random.choice(_LC["actions"])
    subject = random.choice(_LC["subjects"])
    descriptor = f"{action} / {subject}"

    # Save result to room notes (append, don't overwrite)
    q = select(DungeonRoom).where(DungeonRoom.id == room_id).options(selectinload(DungeonRoom.contents))
    res = await db.execute(q)
    room = res.scalar_one_or_none()
    if room:
        lc_note = f"[Location Crafter] Purpose: {purpose} | Focus: {focus} | {descriptor}"
        room.notes = f"{lc_note}\n{room.notes}".strip() if room.notes else lc_note
        await db.flush()

    return {
        "purpose": purpose,
        "focus": focus,
        "action": action,
        "subject": subject,
        "descriptor": descriptor,
    }


async def delete_dungeon(db: AsyncSession, dungeon_id: uuid.UUID) -> bool:
    q = select(Dungeon).where(Dungeon.id == dungeon_id)
    res = await db.execute(q)
    d = res.scalar_one_or_none()
    if not d:
        return False
    await db.delete(d)
    await db.flush()
    return True
