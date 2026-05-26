import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from db.models import HexMap, HexCell


async def create_map(db: AsyncSession, campaign_id: uuid.UUID, scene_name: str,
                     hex_type: int = 2, hex_size: int = 100,
                     cols: int = 20, rows: int = 15) -> HexMap:
    hm = HexMap(id=uuid.uuid4(), campaign_id=campaign_id, scene_name=scene_name,
                hex_type=hex_type, hex_size=hex_size, cols=cols, rows=rows)
    db.add(hm)
    await db.flush()
    return hm


async def get_map(db: AsyncSession, hex_map_id: uuid.UUID) -> HexMap | None:
    return await db.get(HexMap, hex_map_id)


async def get_map_by_scene(db: AsyncSession, campaign_id: uuid.UUID, scene_name: str) -> HexMap | None:
    result = await db.execute(
        select(HexMap).where(HexMap.campaign_id == campaign_id, HexMap.scene_name == scene_name)
    )
    return result.scalar_one_or_none()


async def list_maps(db: AsyncSession, campaign_id: uuid.UUID) -> list[HexMap]:
    result = await db.execute(
        select(HexMap).where(HexMap.campaign_id == campaign_id).order_by(HexMap.created_at)
    )
    return list(result.scalars())


async def get_cell(db: AsyncSession, hex_map_id: uuid.UUID, col: int, row: int) -> HexCell | None:
    result = await db.execute(
        select(HexCell).where(
            HexCell.hex_map_id == hex_map_id,
            HexCell.col == col,
            HexCell.row == row,
        )
    )
    return result.scalar_one_or_none()


async def upsert_cell(db: AsyncSession, hex_map_id: uuid.UUID, col: int, row: int,
                      terrain: str = "unknown", explored: bool = False,
                      has_feature: bool = False, feature_type: str | None = None,
                      vault_path: str | None = None, notes: str = "") -> HexCell:
    cell = await get_cell(db, hex_map_id, col, row)
    if cell is None:
        cell = HexCell(id=uuid.uuid4(), hex_map_id=hex_map_id, col=col, row=row)
        db.add(cell)
    cell.terrain = terrain
    cell.explored = explored
    cell.has_feature = has_feature
    cell.feature_type = feature_type
    cell.vault_path = vault_path
    cell.notes = notes
    await db.flush()
    return cell


async def toggle_explored(db: AsyncSession, hex_map_id: uuid.UUID, col: int, row: int) -> HexCell:
    cell = await get_cell(db, hex_map_id, col, row)
    if cell is None:
        cell = HexCell(id=uuid.uuid4(), hex_map_id=hex_map_id, col=col, row=row, explored=True)
        db.add(cell)
    else:
        cell.explored = not cell.explored
    await db.flush()
    return cell


async def mark_explored(db: AsyncSession, hex_map_id: uuid.UUID, col: int, row: int) -> HexCell:
    cell = await get_cell(db, hex_map_id, col, row)
    if cell is None:
        cell = HexCell(id=uuid.uuid4(), hex_map_id=hex_map_id, col=col, row=row, explored=True)
        db.add(cell)
    else:
        cell.explored = True
    await db.flush()
    return cell


async def get_all_cells(db: AsyncSession, hex_map_id: uuid.UUID) -> list[HexCell]:
    result = await db.execute(
        select(HexCell).where(HexCell.hex_map_id == hex_map_id).order_by(HexCell.row, HexCell.col)
    )
    return list(result.scalars())


async def get_explored_cells(db: AsyncSession, hex_map_id: uuid.UUID) -> list[HexCell]:
    result = await db.execute(
        select(HexCell).where(HexCell.hex_map_id == hex_map_id, HexCell.explored == True)  # noqa: E712
    )
    return list(result.scalars())
