"""Builds enriched AI context from live DB session data and Obsidian vault notes."""
import re
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from db.crud.session import get_active, get_journal
from db.crud.character import list_for_campaign
from services.obsidian import vault


async def build_session_context(db: AsyncSession, campaign_id: uuid.UUID) -> dict:
    """Return a context dict injected into AI prompts when a campaign is active."""
    session = await get_active(db, campaign_id)
    if session is None:
        return {}

    party = await list_for_campaign(db, campaign_id, include_retainers=False)
    journal = await get_journal(db, session.id)
    recent_journal = [e.text for e in journal[-5:]]  # last 5 entries

    return {
        "session_number": session.session_number,
        "location": session.location,
        "scene": session.scene,
        "active_threads": session.campaign.threads if hasattr(session, "campaign") else [],
        "party": [
            {
                "name": c.name,
                "class": c.character_class,
                "level": c.level,
                "hp": f"{c.hp_current}/{c.hp_max}",
                "status": c.status,
            }
            for c in party
        ],
        "recent_journal": recent_journal,
    }


def build_vault_context(prompt: str, max_notes: int = 3) -> str:
    """Search the vault for notes relevant to the prompt and return excerpts."""
    # Extract significant words (length > 4, not common stop words)
    _STOP = {"about", "after", "before", "their", "there", "where", "which", "would",
             "could", "should", "while", "these", "those", "being", "having"}
    words = [w for w in re.findall(r"[a-zA-Z]{5,}", prompt) if w.lower() not in _STOP][:8]

    seen: set[str] = set()
    excerpts: list[str] = []
    for word in words:
        for note in vault.search(word)[:2]:
            if note["path"] not in seen:
                seen.add(note["path"])
                name = note["metadata"].get("name") or note["path"]
                excerpts.append(f"[{name}]: {note['excerpt'].strip()}")
            if len(excerpts) >= max_notes:
                break
        if len(excerpts) >= max_notes:
            break

    return "\n".join(excerpts)


def format_context_for_prompt(ctx: dict) -> str:
    """Turn a context dict into a compact text block for injection into a prompt."""
    if not ctx:
        return ""
    lines = []
    if ctx.get("location"):
        lines.append(f"Current location: {ctx['location']}")
    if ctx.get("scene"):
        lines.append(f"Scene: {ctx['scene']}")
    if ctx.get("party"):
        party_str = ", ".join(
            f"{p['name']} ({p['class']} {p['level']}, HP {p['hp']})"
            for p in ctx["party"]
        )
        lines.append(f"Party: {party_str}")
    if ctx.get("recent_journal"):
        lines.append("Recent events:")
        for entry in ctx["recent_journal"]:
            lines.append(f"  - {entry}")
    return "\n".join(lines)
