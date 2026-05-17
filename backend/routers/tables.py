import json
import random
from pathlib import Path
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter()

_DATA_DIR = Path(__file__).parent.parent / "data" / "tables"


def _load_system(system: str) -> dict:
    path = _DATA_DIR / f"{system}.json"
    if not path.exists():
        raise HTTPException(status_code=404, detail=f"No tables for system: {system!r}")
    return json.loads(path.read_text())


class RollRequest(BaseModel):
    system: str = "ose"
    table: str
    ai_flavor: bool = False       # if True, wrap result with AI description


class RollResult(BaseModel):
    system: str
    table: str
    result: str
    ai_result: str | None = None


@router.get("/{system}")
async def list_tables(system: str):
    data = _load_system(system)
    return {
        "system": system,
        "tables": {
            name: {
                "description": t.get("description", ""),
                "sides": len(next(iter(t.values())) if isinstance(next(iter(t.values())), list) else []),
            }
            for name, t in data["tables"].items()
        },
    }


@router.post("/roll", response_model=RollResult)
async def roll_table(req: RollRequest):
    data = _load_system(req.system)
    tables = data.get("tables", {})

    if req.table not in tables:
        raise HTTPException(
            status_code=404,
            detail=f"Table {req.table!r} not found. Available: {list(tables)}",
        )

    table = tables[req.table]
    # Find the dice-key (e.g. "d20", "d12", "d8")
    entries = next((v for v in table.values() if isinstance(v, list)), None)
    if not entries:
        raise HTTPException(status_code=500, detail="Malformed table data")

    result = random.choice(entries)

    ai_result = None
    if req.ai_flavor:
        from services.ollama import ollama
        from services.systems import get_system
        sys = get_system(req.system)
        prompt = (
            f"A random table result: \"{result}\"\n"
            "Expand this into 1-2 sentences of vivid in-game flavor text. "
            "Do not repeat the result verbatim — add sensory or narrative detail."
        )
        ai_result = await ollama.generate(prompt, system=sys.system_prompt())

    return RollResult(system=req.system, table=req.table, result=result, ai_result=ai_result)


@router.get("/systems")
async def list_systems_with_tables():
    systems = []
    for path in sorted(_DATA_DIR.glob("*.json")):
        try:
            data = json.loads(path.read_text())
            systems.append({"system": data["system"], "table_count": len(data.get("tables", {}))})
        except Exception:
            pass
    return systems
