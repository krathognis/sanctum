import uuid
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from db import get_db
from db.crud import campaign as crud

router = APIRouter()


class CampaignCreate(BaseModel):
    name: str
    system: str = "ose"
    description: str = ""
    vault_subfolder: str = ""


class CampaignOut(BaseModel):
    id: uuid.UUID
    name: str
    system: str
    description: str
    vault_subfolder: str

    model_config = {"from_attributes": True}


@router.get("/", response_model=list[CampaignOut])
async def list_campaigns(db: AsyncSession = Depends(get_db)):
    return await crud.list_all(db)


@router.post("/", response_model=CampaignOut, status_code=201)
async def create_campaign(body: CampaignCreate, db: AsyncSession = Depends(get_db)):
    return await crud.create(db, **body.model_dump())


@router.get("/{campaign_id}", response_model=CampaignOut)
async def get_campaign(campaign_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    c = await crud.get(db, campaign_id)
    if c is None:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return c


@router.delete("/{campaign_id}", status_code=204)
async def delete_campaign(campaign_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    ok = await crud.delete(db, campaign_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Campaign not found")
