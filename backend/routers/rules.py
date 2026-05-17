import json
import random
import re
from pathlib import Path
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.systems import get_system, SYSTEMS

_DATA = Path(__file__).parent.parent / "data"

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


# --- Reaction / Morale ---

REACTION_TABLE = [
    (2, 2,   "hostile",     "Attacks immediately, no hesitation."),
    (3, 5,   "unfriendly",  "Hostile posture; may attack if provoked."),
    (6, 8,   "uncertain",   "Watching, undecided; could go either way."),
    (9, 11,  "indifferent", "Willing to parley; not yet friendly."),
    (12, 12, "friendly",    "Enthusiastic; may offer aid."),
]

MORALE_TABLE = [
    (2, 2,   "broken",    "Surrenders or flees immediately."),
    (3, 5,   "retreating","Fights defensively, withdrawing."),
    (6, 8,   "holding",   "Continues fighting; resolve is wavering."),
    (9, 11,  "fierce",    "Fights with determination."),
    (12, 12, "fanatical", "Fights to the death, will not retreat."),
]


class SocialRollRequest(BaseModel):
    charisma_modifier: int = 0
    ai_flavor: bool = False
    system: str = "ose"
    context: str = ""


def _lookup(table: list, total: int) -> dict:
    for lo, hi, result, desc in table:
        if lo <= total <= hi:
            return {"result": result, "description": desc}
    return {"result": "unknown", "description": ""}


@router.post("/reaction")
async def reaction_roll(req: SocialRollRequest):
    rolls = [random.randint(1, 6) for _ in range(2)]
    total = sum(rolls) + req.charisma_modifier
    total = max(2, min(12, total))
    outcome = _lookup(REACTION_TABLE, total)
    result = {"rolls": rolls, "modifier": req.charisma_modifier, "total": total, **outcome}
    if req.ai_flavor:
        from services.ollama import ollama
        from services.systems import get_system
        sys = get_system(req.system)
        prompt = (
            f"Reaction roll result: {outcome['result']} ({total}/12). "
            f"Context: {req.context or 'a chance encounter'}. "
            "Write one vivid sentence describing the NPC's body language and expression at this moment."
        )
        result["flavor"] = await ollama.generate(prompt, system=sys.system_prompt())
    return result


@router.post("/morale")
async def morale_roll(req: SocialRollRequest):
    rolls = [random.randint(1, 6) for _ in range(2)]
    total = sum(rolls) + req.charisma_modifier
    total = max(2, min(12, total))
    outcome = _lookup(MORALE_TABLE, total)
    result = {"rolls": rolls, "modifier": req.charisma_modifier, "total": total, **outcome}
    if req.ai_flavor:
        from services.ollama import ollama
        from services.systems import get_system
        sys = get_system(req.system)
        prompt = (
            f"Morale check result: {outcome['result']} ({total}/12). "
            f"Context: {req.context or 'a combat encounter'}. "
            "Write one vivid sentence describing how the creatures or NPCs react in this moment."
        )
        result["flavor"] = await ollama.generate(prompt, system=sys.system_prompt())
    return result


# --- XP Table ---

@router.get("/xp-table")
async def xp_table(system: str = "ose", character_class: str = "default"):
    try:
        data = json.loads((_DATA / "xp_tables.json").read_text())
    except FileNotFoundError:
        raise HTTPException(status_code=500, detail="XP tables not found")
    sys_tables = data.get(system, data.get("ose", {}))
    key = character_class.lower().replace(" ", "-")
    thresholds = sys_tables.get(key, sys_tables.get("default", []))
    return {
        "system": system,
        "character_class": character_class,
        "thresholds": thresholds,
        "levels": [{"level": i + 2, "xp_needed": xp} for i, xp in enumerate(thresholds)],
    }
