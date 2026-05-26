import uuid
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from db import get_db
from db.crud import hexmap as crud

router = APIRouter()


class HexMapCreate(BaseModel):
    campaign_id: uuid.UUID
    scene_name: str
    hex_type: int = 2
    hex_size: int = 100
    cols: int = 20
    rows: int = 15


class HexMapOut(BaseModel):
    id: uuid.UUID
    campaign_id: uuid.UUID
    scene_name: str
    hex_type: int
    hex_size: int
    cols: int
    rows: int

    model_config = {"from_attributes": True}


class HexCellOut(BaseModel):
    id: uuid.UUID
    hex_map_id: uuid.UUID
    col: int
    row: int
    terrain: str
    explored: bool
    has_feature: bool
    feature_type: str | None
    vault_path: str | None
    notes: str

    model_config = {"from_attributes": True}


class HexCellUpsert(BaseModel):
    terrain: str = "unknown"
    explored: bool = False
    has_feature: bool = False
    feature_type: str | None = None
    vault_path: str | None = None
    notes: str = ""


class BulkExplore(BaseModel):
    cells: list[tuple[int, int]]   # list of (col, row) pairs


# --- Hex Maps ---

@router.post("/", response_model=HexMapOut, status_code=201)
async def create_hex_map(body: HexMapCreate, db: AsyncSession = Depends(get_db)):
    return await crud.create_map(db, **body.model_dump())


@router.get("/campaign/{campaign_id}", response_model=list[HexMapOut])
async def list_hex_maps(campaign_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    return await crud.list_maps(db, campaign_id)


@router.get("/{hex_map_id}", response_model=HexMapOut)
async def get_hex_map(hex_map_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    hm = await crud.get_map(db, hex_map_id)
    if hm is None:
        raise HTTPException(status_code=404, detail="Hex map not found")
    return hm


@router.get("/by-scene/{campaign_id}/{scene_name}", response_model=HexMapOut)
async def get_hex_map_by_scene(campaign_id: uuid.UUID, scene_name: str, db: AsyncSession = Depends(get_db)):
    hm = await crud.get_map_by_scene(db, campaign_id, scene_name)
    if hm is None:
        raise HTTPException(status_code=404, detail="No hex map for that scene")
    return hm


# --- Hex Cells ---

@router.get("/{hex_map_id}/cells", response_model=list[HexCellOut])
async def get_all_cells(hex_map_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    return await crud.get_all_cells(db, hex_map_id)


@router.get("/{hex_map_id}/cells/explored", response_model=list[HexCellOut])
async def get_explored_cells(hex_map_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    return await crud.get_explored_cells(db, hex_map_id)


@router.get("/{hex_map_id}/cells/{col}/{row}", response_model=HexCellOut)
async def get_cell(hex_map_id: uuid.UUID, col: int, row: int,
                   db: AsyncSession = Depends(get_db)):
    cell = await crud.get_cell(db, hex_map_id, col, row)
    if cell is None:
        raise HTTPException(status_code=404, detail="Cell not found")
    return cell


@router.put("/{hex_map_id}/cells/{col}/{row}", response_model=HexCellOut)
async def upsert_cell(hex_map_id: uuid.UUID, col: int, row: int,
                      body: HexCellUpsert, db: AsyncSession = Depends(get_db)):
    return await crud.upsert_cell(db, hex_map_id, col, row, **body.model_dump())


@router.post("/{hex_map_id}/cells/{col}/{row}/explore", response_model=HexCellOut)
async def mark_explored(hex_map_id: uuid.UUID, col: int, row: int,
                        db: AsyncSession = Depends(get_db)):
    return await crud.mark_explored(db, hex_map_id, col, row)


@router.post("/{hex_map_id}/cells/{col}/{row}/toggle-explore", response_model=HexCellOut)
async def toggle_explored(hex_map_id: uuid.UUID, col: int, row: int,
                          db: AsyncSession = Depends(get_db)):
    return await crud.toggle_explored(db, hex_map_id, col, row)


@router.post("/{hex_map_id}/explore-bulk", response_model=list[HexCellOut])
async def bulk_explore(hex_map_id: uuid.UUID, body: BulkExplore,
                       db: AsyncSession = Depends(get_db)):
    results = []
    for col, row in body.cells:
        results.append(await crud.mark_explored(db, hex_map_id, col, row))
    return results
