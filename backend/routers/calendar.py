import uuid
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from db import get_db
from db.models import CalendarState

router = APIRouter()

DEFAULT_MONTHS = [
    {"name": f"Month {i}", "days": 30} for i in range(1, 13)
]


class CalendarInit(BaseModel):
    campaign_id: uuid.UUID
    calendar_name: str = "Campaign Calendar"
    year: int = 1
    month: int = 1
    day: int = 1
    hour: int = 8
    months: list = DEFAULT_MONTHS


class AdvanceTime(BaseModel):
    hours: float = 0
    days: int = 0


class RationUpdate(BaseModel):
    character_id: str
    days: int


class CalendarSet(BaseModel):
    year: Optional[int] = None
    month: Optional[int] = None
    day: Optional[int] = None
    hour: Optional[int] = None
    calendar_name: Optional[str] = None
    months: Optional[list] = None
    light_hours: Optional[float] = None


@router.post("/", status_code=201)
async def init_calendar(body: CalendarInit, db: AsyncSession = Depends(get_db)):
    existing = await _get(db, body.campaign_id)
    if existing:
        raise HTTPException(status_code=409, detail="Calendar already exists for this campaign")
    cal = CalendarState(
        id=uuid.uuid4(),
        campaign_id=body.campaign_id,
        calendar_name=body.calendar_name,
        year=body.year,
        month=body.month,
        day=body.day,
        hour=body.hour,
        months=body.months,
        rations={},
        light_hours=6.0,
    )
    db.add(cal)
    await db.commit()
    await db.refresh(cal)
    return _out(cal)


@router.get("/{campaign_id}")
async def get_calendar(campaign_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    cal = await _get(db, campaign_id)
    if not cal:
        raise HTTPException(status_code=404, detail="Calendar not initialised for this campaign")
    return _out(cal)


@router.patch("/{campaign_id}")
async def set_calendar(campaign_id: uuid.UUID, body: CalendarSet, db: AsyncSession = Depends(get_db)):
    cal = await _get(db, campaign_id)
    if not cal:
        raise HTTPException(status_code=404, detail="Calendar not found")
    for field, val in body.model_dump(exclude_none=True).items():
        setattr(cal, field, val)
    await db.commit()
    await db.refresh(cal)
    return _out(cal)


@router.post("/{campaign_id}/advance")
async def advance_time(campaign_id: uuid.UUID, body: AdvanceTime, db: AsyncSession = Depends(get_db)):
    cal = await _get(db, campaign_id)
    if not cal:
        raise HTTPException(status_code=404, detail="Calendar not found")

    total_hours = cal.hour + body.hours + (body.days * 24)
    extra_days = int(total_hours // 24)
    cal.hour = int(total_hours % 24)

    # Advance days through months
    day = cal.day + extra_days
    month = cal.month
    year = cal.year
    months = cal.months or DEFAULT_MONTHS

    while True:
        month_idx = (month - 1) % len(months)
        days_in_month = months[month_idx].get("days", 30)
        if day <= days_in_month:
            break
        day -= days_in_month
        month += 1
        if month > len(months):
            month = 1
            year += 1

    cal.day = day
    cal.month = month
    cal.year = year

    # Drain light
    cal.light_hours = max(0.0, cal.light_hours - body.hours - (body.days * 24))

    await db.commit()
    await db.refresh(cal)
    return _out(cal)


@router.post("/{campaign_id}/rations")
async def set_rations(campaign_id: uuid.UUID, body: RationUpdate, db: AsyncSession = Depends(get_db)):
    cal = await _get(db, campaign_id)
    if not cal:
        raise HTTPException(status_code=404, detail="Calendar not found")
    rations = dict(cal.rations or {})
    rations[body.character_id] = body.days
    cal.rations = rations
    await db.commit()
    await db.refresh(cal)
    return _out(cal)


@router.post("/{campaign_id}/light")
async def set_light(campaign_id: uuid.UUID, hours: float, db: AsyncSession = Depends(get_db)):
    cal = await _get(db, campaign_id)
    if not cal:
        raise HTTPException(status_code=404, detail="Calendar not found")
    cal.light_hours = max(0.0, hours)
    await db.commit()
    await db.refresh(cal)
    return {"light_hours": cal.light_hours}


# --- Helpers ---

async def _get(db: AsyncSession, campaign_id: uuid.UUID) -> CalendarState | None:
    result = await db.execute(select(CalendarState).where(CalendarState.campaign_id == campaign_id))
    return result.scalar_one_or_none()


def _out(cal: CalendarState) -> dict:
    months = cal.months or DEFAULT_MONTHS
    month_idx = (cal.month - 1) % len(months)
    month_name = months[month_idx].get("name", f"Month {cal.month}")
    return {
        "campaign_id": str(cal.campaign_id),
        "calendar_name": cal.calendar_name,
        "year": cal.year,
        "month": cal.month,
        "month_name": month_name,
        "day": cal.day,
        "hour": cal.hour,
        "display": f"Year {cal.year}, {month_name} {cal.day}, Hour {cal.hour:02d}:00",
        "months": cal.months,
        "rations": cal.rations,
        "light_hours": cal.light_hours,
    }
