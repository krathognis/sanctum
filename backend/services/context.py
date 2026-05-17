"""Builds enriched AI context by pulling live session + party data from the DB."""
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from db.crud.session import get_active, get_journal
from db.crud.character import list_for_campaign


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
