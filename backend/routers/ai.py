import uuid
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession

from db import get_db
from services.ollama import ollama
from services.systems import get_system
from services.context import build_session_context, format_context_for_prompt, build_vault_context

router = APIRouter()


class ExpandRequest(BaseModel):
    system: str = "ose"
    context: dict[str, Any] = {}
    campaign_id: uuid.UUID | None = None   # injects live session + vault context
    model: str | None = None               # override default Ollama model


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
    campaign_id: uuid.UUID | None = None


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


async def _enrich_system_prompt(base: str, campaign_id: uuid.UUID | None,
                               db: AsyncSession, prompt: str = "") -> str:
    """Append live session context + relevant vault notes to the system prompt."""
    parts = [base]

    if campaign_id is not None:
        ctx = await build_session_context(db, campaign_id)
        extra = format_context_for_prompt(ctx)
        if extra:
            parts.append(f"Current campaign context:\n{extra}")

    if prompt:
        vault_ctx = build_vault_context(prompt)
        if vault_ctx:
            parts.append(f"Relevant lore from vault:\n{vault_ctx}")

    return "\n\n".join(parts)


@router.post("/expand/scene")
async def expand_scene(req: SceneExpandRequest, db: AsyncSession = Depends(get_db)):
    sys = get_system(req.system)
    prompt = sys.scene_prompt.format(description=req.description, context=req.context)
    system_prompt = await _enrich_system_prompt(sys.system_prompt(), req.campaign_id, db, prompt)
    text = await ollama.generate(prompt, system=system_prompt, model=req.model)
    return {"result": text, "system": req.system}


@router.post("/expand/npc")
async def expand_npc(req: NPCExpandRequest, db: AsyncSession = Depends(get_db)):
    sys = get_system(req.system)
    prompt = sys.npc_prompt.format(npc_name=req.npc_name, role=req.role, context=req.context)
    system_prompt = await _enrich_system_prompt(sys.system_prompt(), req.campaign_id, db, prompt)
    text = await ollama.generate(prompt, system=system_prompt, model=req.model)
    return {"result": text, "system": req.system}


@router.post("/expand/location")
async def expand_location(req: LocationExpandRequest, db: AsyncSession = Depends(get_db)):
    sys = get_system(req.system)
    prompt = sys.location_prompt.format(
        location_name=req.location_name, terrain=req.terrain, context=req.context
    )
    system_prompt = await _enrich_system_prompt(sys.system_prompt(), req.campaign_id, db, prompt)
    text = await ollama.generate(prompt, system=system_prompt, model=req.model)
    return {"result": text, "system": req.system}


@router.post("/query")
async def query(req: QueryRequest, db: AsyncSession = Depends(get_db)):
    try:
        sys = get_system(req.system)
        system_prompt = await _enrich_system_prompt(sys.system_prompt(), req.campaign_id, db)
    except ValueError:
        system_prompt = None

    full_prompt = req.prompt
    if req.context:
        full_prompt = f"Context: {req.context}\n\n{req.prompt}"

    text = await ollama.generate(full_prompt, system=system_prompt)
    return {"result": text, "system": req.system}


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


# --- NPC Dialog ---

class DialogTurn(BaseModel):
    role: str   # "player" | "npc"
    text: str


class DialogRequest(BaseModel):
    npc_name: str
    npc_vault_path: str | None = None   # load persona from this vault note
    history: list[DialogTurn] = []      # prior turns — client owns state
    player_input: str
    system: str = "ose"
    campaign_id: uuid.UUID | None = None
    model: str | None = None


@router.post("/dialog")
async def npc_dialog(req: DialogRequest, db: AsyncSession = Depends(get_db)):
    from services.obsidian import vault

    sys = get_system(req.system)

    # Build NPC persona from vault note if provided
    persona_lines = [f"You are {req.npc_name}, an NPC in this solo RPG campaign."]
    if req.npc_vault_path:
        note = vault.read(req.npc_vault_path)
        if note and note["content"].strip():
            persona_lines.append(f"Your character notes:\n{note['content'][:600]}")

    persona = "\n".join(persona_lines)
    system_prompt = (
        f"{sys.system_prompt()}\n\n"
        f"{persona}\n\n"
        "Respond in character. Keep replies to 2-4 sentences. "
        "Stay in the setting's tone. Never break character or refer to yourself as an AI."
    )
    system_prompt = await _enrich_system_prompt(system_prompt, req.campaign_id, db)

    # Build Ollama chat history
    messages: list[dict] = []
    for turn in req.history[-12:]:   # cap at 12 turns to control context size
        role = "user" if turn.role == "player" else "assistant"
        messages.append({"role": role, "content": turn.text})
    messages.append({"role": "user", "content": req.player_input})

    response = await ollama.chat(messages, system=system_prompt, model=req.model)
    return {"npc_name": req.npc_name, "response": response, "system": req.system}


# --- Encounter Builder ---

class EncounterRequest(BaseModel):
    dungeon_level: int = 1
    terrain: str = "dungeon"
    party_size: int = 1
    party_level: int = 1
    system: str = "ose"
    campaign_id: uuid.UUID | None = None
    model: str | None = None


@router.post("/encounter")
async def build_encounter(req: EncounterRequest, db: AsyncSession = Depends(get_db)):
    sys = get_system(req.system)
    prompt = (
        f"Generate a {sys.name} encounter for solo play:\n"
        f"- Setting: {req.terrain} (dungeon level {req.dungeon_level})\n"
        f"- Party: {req.party_size} character(s) at level {req.party_level}\n"
        f"Include: monster type and number, their immediate behaviour, morale rating, "
        f"and any treasure or loot hint. Scale to be challenging but survivable for a solo player. "
        f"3-5 sentences."
    )
    system_prompt = await _enrich_system_prompt(sys.system_prompt(), req.campaign_id, db, prompt)
    result = await ollama.generate(prompt, system=system_prompt, model=req.model)
    return {
        "encounter": result,
        "system": req.system,
        "terrain": req.terrain,
        "dungeon_level": req.dungeon_level,
    }


# --- Treasure Generator ---

class TreasureRequest(BaseModel):
    dungeon_level: int = 1
    treasure_type: str = "room"   # room | hoard | personal | cache | incidental
    system: str = "ose"
    model: str | None = None


@router.post("/treasure")
async def generate_treasure(req: TreasureRequest):
    sys = get_system(req.system)
    prompt = (
        f"Generate {sys.name} treasure for a {req.treasure_type} at dungeon level {req.dungeon_level}.\n"
        f"List coin amounts (copper/silver/gold/platinum as appropriate), any gems or jewellery "
        f"with approximate value, and magic items only if level-appropriate (level 1-2: rare; 3+: possible). "
        f"Describe each item with one evocative sensory detail. 3-6 items total."
    )
    result = await ollama.generate(prompt, system=sys.system_prompt(), model=req.model)
    return {
        "treasure": result,
        "system": req.system,
        "dungeon_level": req.dungeon_level,
        "treasure_type": req.treasure_type,
    }
