import json
import random
import re
from pathlib import Path
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.systems import get_system, SYSTEMS

_DATA = Path(__file__).parent.parent / "data"
_OSE_CLASSES = _DATA / "ose_classes.json"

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

@router.get("/classes")
async def list_classes(system: str = "ose"):
    """Return class list for a system with HD, max level, and XP thresholds."""
    try:
        data = json.loads(_OSE_CLASSES.read_text())
    except FileNotFoundError:
        raise HTTPException(status_code=500, detail="OSE class data not found")

    xp_data = json.loads((_DATA / "xp_tables.json").read_text())
    sys_xp = xp_data.get(system, xp_data.get("ose", {}))

    if system in ("ose", "ose_advanced"):
        classes = data.get("standard", [])
        if system == "ose_advanced":
            classes = classes + data.get("advanced", {}).get("classes", []) + data.get("advanced", {}).get("races", [])
    else:
        # For non-OSE systems, return minimal placeholder data
        return {"system": system, "classes": [], "note": "Full class data only available for ose/ose_advanced"}

    result = []
    for c in classes:
        key = c["name"].lower().replace("-", "-").replace(" ", "-")
        result.append({
            "name": c["name"],
            "abbreviation": c.get("abbreviation", ""),
            "hit_die": c["hit_die"],
            "max_level": c.get("max_level", 14),
            "prime_requisite": c.get("prime_requisite", []),
            "armor": c.get("armor", ""),
            "weapons": c.get("weapons", ""),
            "spells": c.get("spells", False),
            "special": c.get("special", []),
            "saves_at_level_1": c.get("saves_at_level_1", {}),
            "xp_thresholds": sys_xp.get(key, c.get("xp_thresholds", [])),
        })
    return {"system": system, "classes": result}


@router.get("/classes/{class_name}")
async def get_class(class_name: str, system: str = "ose"):
    result = await list_classes(system)
    match = next((c for c in result["classes"] if c["name"].lower() == class_name.lower()), None)
    if not match:
        raise HTTPException(status_code=404, detail=f"Class not found: {class_name!r} in system {system!r}")
    return match


@router.get("/dungeon-procedures")
async def get_dungeon_procedures():
    """Return OSE dungeon turn procedures and light source data."""
    try:
        data = json.loads(_OSE_CLASSES.read_text())
    except FileNotFoundError:
        raise HTTPException(status_code=500, detail="OSE class data not found")
    return {
        "procedures": data.get("dungeon_procedures", {}),
        "light_sources": data.get("light_sources", {}),
    }


# --- Weather ---

_WEATHER_DATA = None

def _load_weather():
    global _WEATHER_DATA
    if _WEATHER_DATA is None:
        path = _DATA / "tables" / "weather.json"
        _WEATHER_DATA = json.loads(path.read_text())
    return _WEATHER_DATA


VALID_SEASONS = {"winter", "spring", "summer", "autumn", "hitching", "vague"}
EFFECT_LABELS = {
    "I": "Travel impeded (-2 Travel Points)",
    "V": "Poor visibility (encounter distance halved, +1-in-6 lost chance)",
    "W": "Wet conditions (campfire difficult)",
}


class WeatherRequest(BaseModel):
    season: str = "summer"
    ai_flavor: bool = False
    system: str = "ose"
    context: str = ""


@router.post("/weather")
async def roll_weather(req: WeatherRequest):
    season = req.season.lower()
    if season not in VALID_SEASONS:
        raise HTTPException(status_code=400, detail=f"Unknown season: {season!r}. Valid: {sorted(VALID_SEASONS)}")

    data = _load_weather()
    table_key = "unseasons" if season in ("hitching", "vague") else "seasons"
    table = data[table_key][season]["table"]

    rolls = [random.randint(1, 6) for _ in range(2)]
    total = sum(rolls)
    entry = next((e for e in table if e["roll"] == total), table[-1])

    effects = entry.get("effects", [])
    result = {
        "rolls": rolls,
        "total": total,
        "season": season,
        "description": entry["description"],
        "effects": effects,
        "effect_descriptions": [EFFECT_LABELS[e] for e in effects],
        "travel_impeded": "I" in effects,
        "poor_visibility": "V" in effects,
        "wet_conditions": "W" in effects,
    }

    if req.ai_flavor:
        from services.ollama import ollama
        sys = get_system(req.system)
        ctx = f" {req.context}" if req.context else ""
        prompt = (
            f"Weather this day: {entry['description']}."
            f" Effects: {', '.join(effects) or 'none'}.{ctx}"
            " Write one atmospheric sentence describing what the travellers experience as they set out."
        )
        result["flavor"] = await ollama.generate(prompt, system=sys.system_prompt())

    return result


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
