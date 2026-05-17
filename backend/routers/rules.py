import random
import re
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.systems import get_system, SYSTEMS

router = APIRouter()

DICE_RE = re.compile(r"^(\d+)d(\d+)([+-]\d+)?$", re.IGNORECASE)


def roll_dice(notation: str) -> dict:
    """Parse and roll XdY+Z notation. Returns individual rolls and total."""
    m = DICE_RE.match(notation.strip())
    if not m:
        raise ValueError(f"Invalid dice notation: {notation!r}")
    count, sides, modifier = int(m[1]), int(m[2]), int(m[3] or 0)
    rolls = [random.randint(1, sides) for _ in range(count)]
    return {"notation": notation, "rolls": rolls, "modifier": modifier, "total": sum(rolls) + modifier}


class RollRequest(BaseModel):
    notation: str       # e.g. "2d6", "1d20+3"
    reason: str = ""    # what the roll is for (logged only)
    system: str = "ose"


class RulesQueryRequest(BaseModel):
    question: str
    system: str = "ose"


@router.post("/roll")
async def roll(req: RollRequest):
    try:
        result = roll_dice(req.notation)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {**result, "reason": req.reason, "system": req.system}


@router.get("/systems")
async def list_systems():
    return [
        {"id": sid, "name": s.name, "dice_notation": s.dice_notation}
        for sid, s in SYSTEMS.items()
    ]


@router.get("/systems/{system_id}")
async def get_system_info(system_id: str):
    try:
        sys = get_system(system_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return {
        "id": sys.id,
        "name": sys.name,
        "tone": sys.tone,
        "setting_notes": sys.setting_notes,
        "dice_notation": sys.dice_notation,
        "common_rules": sys.common_rules,
    }


@router.post("/query")
async def rules_query(req: RulesQueryRequest):
    """Ask a rules clarification question; AI answers within system context."""
    from services.ollama import ollama
    sys = get_system(req.system)
    system_prompt = (
        f"{sys.system_prompt()}\n"
        "Answer rules questions accurately and concisely. "
        "If unsure, say so rather than inventing mechanics."
    )
    answer = await ollama.generate(req.question, system=system_prompt)
    return {"answer": answer, "system": req.system}
