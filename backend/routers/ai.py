from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Any

from services.ollama import ollama
from services.systems import get_system

router = APIRouter()


class ExpandRequest(BaseModel):
    system: str = "ose"
    context: dict[str, Any] = {}


class SceneExpandRequest(ExpandRequest):
    description: str


class NPCExpandRequest(ExpandRequest):
    npc_name: str
    role: str = "commoner"


class LocationExpandRequest(ExpandRequest):
    location_name: str
    terrain: str = "dungeon"


class QueryRequest(BaseModel):
    prompt: str
    system: str = "ose"
    context: dict[str, Any] = {}


@router.post("/expand/scene")
async def expand_scene(req: SceneExpandRequest):
    sys = get_system(req.system)
    prompt = sys.scene_prompt.format(
        description=req.description,
        context=req.context,
    )
    text = await ollama.generate(prompt, system=sys.system_prompt())
    return {"result": text, "system": req.system}


@router.post("/expand/npc")
async def expand_npc(req: NPCExpandRequest):
    sys = get_system(req.system)
    prompt = sys.npc_prompt.format(
        npc_name=req.npc_name,
        role=req.role,
        context=req.context,
    )
    text = await ollama.generate(prompt, system=sys.system_prompt())
    return {"result": text, "system": req.system}


@router.post("/expand/location")
async def expand_location(req: LocationExpandRequest):
    sys = get_system(req.system)
    prompt = sys.location_prompt.format(
        location_name=req.location_name,
        terrain=req.terrain,
        context=req.context,
    )
    text = await ollama.generate(prompt, system=sys.system_prompt())
    return {"result": text, "system": req.system}


@router.post("/query")
async def query(req: QueryRequest):
    try:
        sys = get_system(req.system)
        system_prompt = sys.system_prompt()
    except ValueError:
        system_prompt = None

    full_prompt = req.prompt
    if req.context:
        full_prompt = f"Context: {req.context}\n\n{req.prompt}"

    text = await ollama.generate(full_prompt, system=system_prompt)
    return {"result": text, "system": req.system}


class HandoutRequest(BaseModel):
    type: str        # location | npc | item | rumor | document | faction
    name: str
    context: str = ""
    system: str = "ose"


_HANDOUT_PROMPTS: dict[str, str] = {
    "location": (
        "Write a vivid GM location description for \"{name}\" suitable as a player handout. "
        "2-3 sentences of atmosphere plus one notable feature and one subtle danger. "
        "Context: {context}"
    ),
    "npc": (
        "Write a brief NPC introduction for \"{name}\" as a player-facing handout: "
        "one sentence of appearance, one of personality, one memorable quote. "
        "Context: {context}"
    ),
    "item": (
        "Write a player handout describing the item or treasure \"{name}\": "
        "appearance, apparent age or origin, and one intriguing property. "
        "Context: {context}"
    ),
    "rumor": (
        "Write a tavern rumor or adventure hook about \"{name}\" as overheard gossip. "
        "1-2 sentences, plausible but not certain. Context: {context}"
    ),
    "document": (
        "Write a short in-world document or inscription titled \"{name}\". "
        "Match the period and tone of the setting. 3-5 sentences. Context: {context}"
    ),
    "faction": (
        "Write a brief player-facing description of the faction \"{name}\": "
        "reputation, apparent goals, and one known leader or symbol. Context: {context}"
    ),
}


@router.post("/handout")
async def generate_handout(req: HandoutRequest):
    sys = get_system(req.system)
    template = _HANDOUT_PROMPTS.get(req.type, _HANDOUT_PROMPTS["document"])
    prompt = template.format(name=req.name, context=req.context or "none provided")
    text = await ollama.generate(prompt, system=sys.system_prompt())
    return {"result": text, "type": req.type, "name": req.name, "system": req.system}


@router.get("/models")
async def list_models():
    try:
        models = await ollama.list_models()
        return {"models": models}
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Ollama unavailable: {e}")


@router.get("/systems")
async def list_systems():
    from services.systems import SYSTEMS
    return {
        "systems": [
            {"id": sid, "name": s.name, "tone": s.tone}
            for sid, s in SYSTEMS.items()
        ]
    }
