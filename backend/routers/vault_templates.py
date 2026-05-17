"""Obsidian vault template management — create stub notes from named templates."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Any

from services.obsidian import vault

router = APIRouter()

TEMPLATES: dict[str, dict] = {
    "npc": {
        "folder": "_Templates",
        "filename": "NPC.md",
        "default_folder": "NPCs",
        "metadata": {
            "type": "npc",
            "status": "active",
            "race": "",
            "occupation": "",
            "location": "",
            "faction": "",
            "disposition": "neutral",
            "ai_generated": False,
            "pending_review": False,
        },
        "body": (
            "## Description\n\n"
            "<!-- Physical appearance, mannerisms, voice -->\n\n"
            "## Personality\n\n"
            "<!-- Motivations, fears, secrets -->\n\n"
            "## History\n\n"
            "<!-- Background and notable events -->\n\n"
            "## Relationships\n\n"
            "<!-- Known connections to other NPCs or factions -->\n\n"
            "## Rumors\n\n"
            "<!-- What others say about this NPC -->\n\n"
            "## Session Notes\n\n"
            "<!-- Running notes from sessions -->\n"
        ),
    },
    "location": {
        "folder": "_Templates",
        "filename": "Location.md",
        "default_folder": "Locations",
        "metadata": {
            "type": "location",
            "terrain": "unknown",
            "status": "unknown",
            "hex": "",
            "region": "",
            "ai_generated": False,
            "pending_review": False,
        },
        "body": (
            "## Overview\n\n"
            "<!-- What is this place? What is its significance? -->\n\n"
            "## Description\n\n"
            "<!-- Sensory details — what the PCs see, hear, smell -->\n\n"
            "## History\n\n"
            "<!-- Past events that shaped this location -->\n\n"
            "## Notable Features\n\n"
            "<!-- Points of interest, hazards, secrets -->\n\n"
            "## Inhabitants\n\n"
            "<!-- Who or what lives here -->\n\n"
            "## Rumors\n\n"
            "<!-- What adventurers have heard about this place -->\n\n"
            "## Session Notes\n\n"
        ),
    },
    "session": {
        "folder": "_Templates",
        "filename": "Session.md",
        "default_folder": "Sessions",
        "metadata": {
            "type": "session",
            "session_number": 0,
            "date": "",
            "location": "",
            "party": [],
        },
        "body": (
            "## Scene\n\n"
            "<!-- Where did the session start? What was the situation? -->\n\n"
            "## Events\n\n"
            "<!-- What happened, in order -->\n\n"
            "## Decisions\n\n"
            "<!-- Key choices made by the player -->\n\n"
            "## NPCs Encountered\n\n"
            "## Threads\n\n"
            "- Opened:\n"
            "- Closed:\n"
            "- Advanced:\n\n"
            "## XP & Loot\n\n"
            "## Cliffhanger / Next Scene\n\n"
        ),
    },
    "faction": {
        "folder": "_Templates",
        "filename": "Faction.md",
        "default_folder": "Factions",
        "metadata": {
            "type": "faction",
            "category": "neutral",
            "tier": 1,
            "status": "active",
        },
        "body": (
            "## Overview\n\n"
            "<!-- What is this faction? What do they want? -->\n\n"
            "## Goals\n\n"
            "## Assets\n\n"
            "## Key Members\n\n"
            "## Allies & Enemies\n\n"
            "## Faction Turn Log\n\n"
        ),
    },
    "item": {
        "folder": "_Templates",
        "filename": "Item.md",
        "default_folder": "Items",
        "metadata": {
            "type": "item",
            "rarity": "common",
            "value": "",
            "magical": False,
        },
        "body": (
            "## Description\n\n"
            "## Properties\n\n"
            "## History\n\n"
            "## Current Location\n\n"
        ),
    },
    "quest": {
        "folder": "_Templates",
        "filename": "Quest.md",
        "default_folder": "Quests",
        "metadata": {
            "type": "quest",
            "status": "open",
            "giver": "",
            "reward": "",
        },
        "body": (
            "## Hook\n\n"
            "## Objective\n\n"
            "## Known Information\n\n"
            "## Progress\n\n"
            "## Complications\n\n"
            "## Resolution\n\n"
        ),
    },
}


class FromTemplateRequest(BaseModel):
    template_type: str
    name: str
    folder: str = ""
    prefill: dict[str, Any] = {}


@router.get("/types")
async def list_template_types():
    return [
        {"type": k, "default_folder": v["default_folder"]}
        for k, v in TEMPLATES.items()
    ]


@router.post("/init")
async def init_vault_templates():
    """Write all Templater-compatible template files into _Templates/ in the vault."""
    written = []
    for key, tpl in TEMPLATES.items():
        path = f"_Templates/{tpl['filename']}"
        meta = {**tpl["metadata"], "template": True}
        vault.write(path, tpl["body"], meta)
        written.append(path)
    return {"written": written}


@router.post("/from-template")
async def create_from_template(body: FromTemplateRequest):
    """Create a new vault note from a named template with optional pre-fill."""
    tpl = TEMPLATES.get(body.template_type)
    if not tpl:
        raise HTTPException(status_code=404, detail=f"Unknown template type: {body.template_type!r}")

    folder = body.folder or tpl["default_folder"]
    safe_name = body.name.replace("/", "-").replace("..", "")
    path = f"{folder}/{safe_name}.md"

    if vault.read(path) is not None:
        raise HTTPException(status_code=409, detail=f"Note already exists: {path}")

    meta = {**tpl["metadata"], **body.prefill}
    vault.write(path, tpl["body"], meta)

    return {"path": path, "template_type": body.template_type, "created": True}
