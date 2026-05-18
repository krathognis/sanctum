"""World generation endpoints — Fantasy World Crafter, Society Crafter,
City Crafter, Campaign Crafter (Mythic Magazine Vol 49, 60, 61, 63)."""
import random
import uuid
from datetime import datetime
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from db import get_db
from db.models import Faction, FactionTurn
from services.ollama import ollama
from services.systems import get_system

router = APIRouter()

# ---------------------------------------------------------------------------
# Tables
# ---------------------------------------------------------------------------

SUBGENRES = [
    "Sword & Sorcery — brutal, low magic, pulp adventure; heroes are mercenary survivors",
    "Dark Fantasy — grimdark tone, moral ambiguity, corruption as constant threat",
    "Classic High Fantasy — clear moral stakes, heroic deeds, evil to be defeated",
    "Dying Earth — decadent civilizations, ancient ruins, fading magic",
    "Mythic — gods walk the earth, fate and hubris drive events, mortals are pawns",
    "Weird Fantasy — alien logic, surreal, cosmic horror adjacent; rules bend",
    "Heroic Epic — grand scale, legendary stakes, deeds remembered for generations",
    "Folk Horror — rural isolation, pagan tradition, creeping dread, nature as threat",
    "Post-Collapse — ruins of an advanced past; survivors scavenge and rebuild",
    "Planar — multiple realities, factions of planes, travel between worlds",
]

MYTHOLOGIES = [
    "Creation from conflict — gods warred and the world is the aftermath of their battle",
    "Divine theft or gift — fire, magic, or knowledge stolen from gods or given to mortals",
    "Age cycles — golden to silver to bronze to iron; civilization is in decline",
    "Imprisoned evil — ancient darkness sealed beneath the world, stirring again",
    "Divine abandonment — gods departed or died; mortals stand alone in a silent cosmos",
    "Chosen bloodlines — destiny bound to specific lineages; prophecy shapes events",
    "Cosmic balance — opposing forces sustain the world; disruption threatens everything",
    "World as dream — a sleeping god dreams reality; should it wake, everything ends",
]

MAGIC_SYSTEMS = [
    "Rare — one mage per city-state; magic is feared, isolated, and poorly understood",
    "Uncommon — hedge witches and minor charms; formal guilds are rare luxuries",
    "Moderate — academies exist; adventurers encounter magic regularly",
    "Common — woven into daily life; enchanted goods and craft magic are traded openly",
    "Dominant — magic shapes politics, economy, and warfare; the ungifted are underclass",
    "Waning — once common, now fading; ancient artifacts outnumber living practitioners",
]

THREATS = [
    "A rising empire consuming its neighbors through war and assimilation",
    "An ancient sealed evil breaking free as its prison weakens",
    "Ecological collapse — blight, curse, or unnatural season that will not end",
    "Internal factional civil war threatening to tear civilization apart",
    "Planar incursion — extraplanar entities entering and remaking territory",
    "Plague, magical or mundane, spreading faster than any quarantine can contain",
    "Resource exhaustion — a critical magical component, water source, or food supply failing",
    "Political succession crisis with multiple violent claimants and no clear heir",
]

WORLD_TONES = [
    "Grim — survival is the measure of success; victories are pyrrhic and losses permanent",
    "Adventurous — bold deeds rewarded; danger is real but manageable by the capable",
    "Mysterious — secrets everywhere; ancient lore is unreliable; truth is layered",
    "Hopeful — darkness is real but so is the possibility of light; change is achievable",
    "Epic — grand scale; events will be remembered; the stakes are civilizational",
    "Weird — unsettling undercurrent; reality bends; not everything can be explained",
]

SOCIETY_ORIGINS = [
    "Refugee diaspora — fled catastrophe; culture preserved fiercely in exile",
    "Conquerors who settled — absorbed the conquered culture over generations",
    "Deliberate founding — charter, philosophy, or religious mandate drove establishment",
    "Organic growth — a trade crossroads became a city without anyone planning it",
    "Magical covenant — bound by oath or enchantment at the moment of founding",
    "Survivor community — remnant of a destroyed civilization, carrying its scars",
    "Colonial outpost — established by a distant power that may no longer exist",
    "Nomadic group that settled — still carry nomadic customs, laws, and suspicions",
]

SOCIETY_PRODUCTIVITY = [
    "Mining and metalwork — wealth comes from the earth",
    "Agriculture — breadbasket of the region; everyone needs what they grow",
    "Trade and banking — merchants and moneylenders; neutrality is profitable",
    "Scholarly or arcane — knowledge, libraries, academies draw the learned",
    "Military — professional soldiery, mercenaries; war is the export",
    "Craftsmanship — specialized artisans whose goods are sought region-wide",
    "Religious pilgrimage — a shrine or holy site draws the faithful and their coin",
    "Fishing and maritime trade — lives oriented around water",
]

SOCIETY_DEFENSE = [
    "Walls and standing army — conventional military strength",
    "Alliance network — too many powerful friends to attack safely",
    "Terrain — natural barriers: mountain passes, islands, swamps",
    "Magical protections — wards, bound spirits, ancient curses on attackers",
    "Naval supremacy — controls the waterways; sieges are impossible",
    "Professional mercenary corps on permanent retainer; loyalty bought and kept",
]

SOCIETY_CULTURE = [
    "Honor-bound — oaths and reputation are paramount; debt of honor is law",
    "Mercantile — everything has a price; pragmatism over principle",
    "Scholarly — knowledge valued above wealth; the learned have social power",
    "Martial — strength is respected; weakness disdained; dueling is common",
    "Religious — faith permeates law and custom; priests hold political weight",
    "Artistic — beauty, craft, and performance are the measures of worth",
    "Ancestral — ancestors worshipped; tradition is unchallengeable law",
    "Revolutionary — change is valued; old ways questioned; iconoclasm celebrated",
]

SOCIETY_EVENTS = [
    "A succession dispute erupts within the ruling body",
    "A natural disaster tests infrastructure and solidarity",
    "A foreign delegation arrives with unusual demands",
    "A plague or food shortage creates internal pressure",
    "A charismatic figure rises challenging existing leadership",
    "An old alliance is called upon or broken",
    "A significant discovery changes the society's self-understanding",
    "An external threat forces temporary internal unity",
    "A cultural festival becomes a flashpoint for suppressed tensions",
    "A trade route closes or opens, reshaping the economy",
]

CITY_IDENTITIES = [
    "Crossroads of trade — all roads lead here; the city exists because of commerce",
    "Ancient fortress become city — walls within walls; military origins still visible",
    "Religious center — temple district dominates; pilgrims outnumber citizens",
    "Port city — sea or river defines everything; docks are the true heart",
    "University town — academies and scholars; youth and ambition gather here",
    "Mining or extraction hub — wealth flows outward; workers live in company housing",
    "Political capital — seat of power; every faction has a presence here",
    "Refugee camp that became permanent — still feels temporary even after generations",
    "Market town grown oversize — merchant culture, no other identity",
    "Built on ruins — the old city is below; the new one doesn't ask what it replaced",
]

DISTRICT_FOCUSES = [
    "Commerce — markets, warehouses, trading companies, merchant guilds",
    "Poverty — slums, desperate people, crime, charity houses, survival",
    "Craft — workshops, guild halls, artisans, apprentices, specialized trades",
    "Power — government buildings, courts, wealthy estates, private guards",
    "Faith — temples, shrines, clergy housing, pilgrimage routes, sacred sites",
    "Military — barracks, armories, training grounds, veteran taverns",
    "Vice — gambling dens, pleasure houses, black markets, fences, night life",
    "Scholar — libraries, academies, bookshops, scribes, debate halls",
]

LANDMARKS = [
    "An ancient structure predating the city by centuries; its builders are unknown",
    "A famous inn or tavern where everyone eventually passes through",
    "A contested public space — market, plaza, or park with a disputed history",
    "A prison or judicial building with a grim reputation",
    "A guild hall with political power far exceeding its stated purpose",
    "A temple or shrine with unusual practices the mainstream church tolerates uneasily",
    "A ruined or abandoned building everyone knows is haunted; no one goes there",
    "A natural feature — river, spring, cliff, ancient tree — incorporated into city life",
    "A monument to a controversial figure; one faction's hero is another's villain",
    "A hidden place known to locals but invisible to outsiders",
]

CAMPAIGN_HOOKS = [
    "Personal — a loss, debt, obligation, or identity question that cannot be ignored",
    "Moral — an injustice witnessed that demands response even at personal cost",
    "Opportunity — wealth, power, or knowledge within reach for those willing to take it",
    "Danger — a threat that will reach the PC regardless of whether they engage it",
    "Mystery — an unanswered question that will not leave the PC alone",
    "Duty — faction, family, or faith calls; refusal has a cost",
    "Accident — circumstances pull the PC in; they didn't choose this",
    "Prophecy or omen — destiny made explicit; the question is how, not whether",
]

CAMPAIGN_GOALS = [
    "Defeat a specific antagonist who cannot be reasoned with or avoided",
    "Recover or destroy a specific object, place, or piece of knowledge",
    "Unite fractured factions against a common threat before it's too late",
    "Survive and escape a hostile situation that grows more complex over time",
    "Uncover and expose a hidden truth that powerful people want buried",
    "Claim or defend a place, title, or legacy against competing claimants",
]

CAMPAIGN_INFLUENCES = [
    "A faction with its own agenda that uses the PC as an unwitting instrument",
    "A mentor with hidden knowledge — and a hidden cost for sharing it",
    "A rival who mirrors the PC's path but made different choices",
    "An NPC whose fate is directly tied to the PC's decisions",
    "A countdown — something will happen regardless of PC action; can only shape how",
    "A recurring antagonist who adapts to and learns from the PC's methods",
    "A resource or reputation the PC must manage and can lose",
    "A moral tension that admits no clean resolution; only trade-offs",
]

RIVALS = [
    "A former ally who believes the PC betrayed them",
    "A competitor after the same goal with different methods and fewer scruples",
    "An authority figure who sees the PC as a threat to order",
    "A mirror image — same background, opposite values",
    "A villain who respects the PC and considers this a worthy contest",
    "Someone the PC wronged, justifiably, who hasn't forgotten",
]

# Event Crafter Collections (Mythic Magazine Vol 51/62)
WORLD_EVENT_TYPES = [
    "Conspiracy — a hidden faction makes a covert move against a rival or public figure",
    "Creature Feature — a dangerous beast or monster emerges near a settled area",
    "Catastrophe — a natural or magical disaster reshapes a local region",
    "Quest Waypoint — a new destination, rumour, or opportunity becomes widely known",
    "Mercenary Mission — armed conflict erupts between two factions or powers",
    "Treasure Emergence — a significant discovery or windfall becomes public knowledge",
    "Political Upheaval — leadership within a power structure is challenged or overthrown",
    "Trade Disruption — a key route, resource, or market is closed, contested, or opened",
]


def _pick(table: list) -> str:
    return random.choice(table)


def _pick_n(table: list, n: int) -> list[str]:
    return random.sample(table, min(n, len(table)))


# ---------------------------------------------------------------------------
# Request models
# ---------------------------------------------------------------------------

class WorldSetupRequest(BaseModel):
    system: str = "ose"
    seed: str = ""          # optional free-text seed / constraint
    ai_expand: bool = True
    model: Optional[str] = None


class SocietyRequest(BaseModel):
    name: str = ""          # faction / society name (optional)
    system: str = "ose"
    seed: str = ""
    ai_expand: bool = True
    model: Optional[str] = None


class SettlementRequest(BaseModel):
    name: str = ""
    society: str = ""       # parent society/faction name
    system: str = "ose"
    seed: str = ""
    ai_expand: bool = True
    model: Optional[str] = None


class CampaignRequest(BaseModel):
    world_context: str = ""   # paste world/society output here for coherence
    system: str = "ose"
    seed: str = ""
    ai_expand: bool = True
    model: Optional[str] = None


class WorldTickRequest(BaseModel):
    campaign_id: uuid.UUID
    system: str = "ose"
    ai_expand: bool = True
    model: Optional[str] = None


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@router.post("/setup")
async def world_setup(req: WorldSetupRequest):
    """Fantasy World Crafter (Vol 60) — generates world-level structure."""
    rolls = {
        "subgenre":   _pick(SUBGENRES),
        "mythology":  _pick(MYTHOLOGIES),
        "magic":      _pick(MAGIC_SYSTEMS),
        "threats":    _pick_n(THREATS, 2),
        "tone":       _pick(WORLD_TONES),
    }

    result = {
        "subgenre":  rolls["subgenre"],
        "mythology": rolls["mythology"],
        "magic":     rolls["magic"],
        "threats":   rolls["threats"],
        "tone":      rolls["tone"],
        "society":   None,
        "description": None,
    }

    if req.ai_expand:
        sys = get_system(req.system)
        seed_line = f"\nAdditional constraint from the referee: {req.seed}" if req.seed else ""
        prompt = (
            f"You are generating a world for solo {sys.name} play.\n"
            f"Sub-genre: {rolls['subgenre']}\n"
            f"Mythology: {rolls['mythology']}\n"
            f"Magic: {rolls['magic']}\n"
            f"Primary threat: {rolls['threats'][0]}\n"
            f"Secondary threat: {rolls['threats'][1]}\n"
            f"Tone: {rolls['tone']}{seed_line}\n\n"
            "Write a concise world overview (3-4 sentences) describing this world as a referee would "
            "use it to set mood and context. Then write one Adventure Seed (1-2 sentences) "
            "that fits this world and draws a solo adventurer in immediately. "
            "Format as:\nOVERVIEW: <text>\nSEED: <text>"
        )
        expanded = await ollama.generate(prompt, system=sys.system_prompt(), model=req.model)
        result["description"] = expanded

    return result


@router.post("/society")
async def society_crafter(req: SocietyRequest):
    """Society Crafter (Vol 49) — generates a faction or civilization."""
    name = req.name or "the society"
    rolls = {
        "origin":       _pick(SOCIETY_ORIGINS),
        "productivity": _pick(SOCIETY_PRODUCTIVITY),
        "defense":      _pick(SOCIETY_DEFENSE),
        "culture":      _pick(SOCIETY_CULTURE),
        "event":        _pick(SOCIETY_EVENTS),
    }

    result = {
        "name":        req.name,
        "origin":      rolls["origin"],
        "productivity": rolls["productivity"],
        "defense":     rolls["defense"],
        "culture":     rolls["culture"],
        "current_event": rolls["event"],
        "description": None,
        "covenants":   None,
        "legend":      None,
    }

    if req.ai_expand:
        sys = get_system(req.system)
        seed_line = f"\nReferee note: {req.seed}" if req.seed else ""
        prompt = (
            f"Generate a faction/civilization for {sys.name} solo play.\n"
            f"Name: {name}\n"
            f"Origin: {rolls['origin']}\n"
            f"Productivity: {rolls['productivity']}\n"
            f"Defense: {rolls['defense']}\n"
            f"Culture: {rolls['culture']}\n"
            f"Current event: {rolls['event']}{seed_line}\n\n"
            "Write the following, each on its own labeled line:\n"
            "DESCRIPTION: One sentence capturing who this society is and what makes them distinct.\n"
            "COVENANT: One law, oath, or taboo that binds this society — something with teeth.\n"
            "LEGEND: One piece of lore, a founding myth or famous deed, in one sentence.\n"
            "HOOK: One way an outsider PC might get entangled with this society."
        )
        expanded = await ollama.generate(prompt, system=sys.system_prompt(), model=req.model)
        result["description"] = expanded

    return result


@router.post("/settlement")
async def city_crafter(req: SettlementRequest):
    """City Crafter (Vol 61) — generates a settlement with districts and landmarks."""
    name = req.name or "the settlement"
    districts = [_pick(DISTRICT_FOCUSES) for _ in range(5)]
    landmarks = _pick_n(LANDMARKS, 4)

    rolls = {
        "identity":   _pick(CITY_IDENTITIES),
        "districts":  districts,
        "landmarks":  landmarks,
    }

    result = {
        "name":       req.name,
        "society":    req.society,
        "identity":   rolls["identity"],
        "districts":  rolls["districts"],
        "landmarks":  rolls["landmarks"],
        "description": None,
    }

    if req.ai_expand:
        sys = get_system(req.system)
        seed_line = f"\nReferee note: {req.seed}" if req.seed else ""
        society_line = f"\nParent society / faction: {req.society}" if req.society else ""
        prompt = (
            f"Generate a settlement for {sys.name} solo play.\n"
            f"Name: {name}{society_line}\n"
            f"Identity: {rolls['identity']}\n"
            f"Districts: {'; '.join(f'({i+1}) {d}' for i, d in enumerate(districts))}\n"
            f"Landmarks: {'; '.join(f'({i+1}) {l}' for i, l in enumerate(landmarks))}{seed_line}\n\n"
            "Write the following, each on its own labeled line:\n"
            "DESCRIPTION: Two sentences — what does a traveller notice first, and what is the city's "
            "defining tension or character?\n"
            "DISTRICT_NAMES: Five short names (2-3 words each), comma-separated, matching the district order above.\n"
            "LANDMARK_NAMES: Four short names (2-4 words each), comma-separated, matching the landmark order above.\n"
            "RUMOUR: One piece of street gossip that could become an adventure hook."
        )
        expanded = await ollama.generate(prompt, system=sys.system_prompt(), model=req.model)
        result["description"] = expanded

    return result


@router.post("/campaign")
async def campaign_crafter(req: CampaignRequest):
    """Campaign Crafter (Vol 63) — generates campaign arc structure with rival."""
    rolls = {
        "hook":      _pick(CAMPAIGN_HOOKS),
        "goal":      _pick(CAMPAIGN_GOALS),
        "influence": _pick_n(CAMPAIGN_INFLUENCES, 2),
        "rival":     _pick(RIVALS),
    }

    result = {
        "hook":        rolls["hook"],
        "goal":        rolls["goal"],
        "influences":  rolls["influence"],
        "rival":       rolls["rival"],
        "description": None,
    }

    if req.ai_expand:
        sys = get_system(req.system)
        seed_line = f"\nReferee seed: {req.seed}" if req.seed else ""
        ctx_line = f"\nWorld context: {req.world_context}" if req.world_context else ""
        prompt = (
            f"Generate a campaign arc for solo {sys.name} play.\n"
            f"Hook: {rolls['hook']}\n"
            f"End goal: {rolls['goal']}\n"
            f"Running influence 1: {rolls['influence'][0]}\n"
            f"Running influence 2: {rolls['influence'][1]}\n"
            f"Rival type: {rolls['rival']}{ctx_line}{seed_line}\n\n"
            "Write the following, each on its own labeled line:\n"
            "HOOK: One sentence — the specific inciting incident that pulls the PC in.\n"
            "GOAL: One sentence — the concrete end state; what does success look like?\n"
            "RIVAL: One sentence — name and describe the rival and why this is personal.\n"
            "COMPLICATION: One sentence — an element that will make the goal harder than expected.\n"
            "OPENING_SCENE: Two sentences — describe the very first scene that opens this campaign."
        )
        expanded = await ollama.generate(prompt, system=sys.system_prompt(), model=req.model)
        result["description"] = expanded

    return result


@router.post("/tick")
async def world_tick(req: WorldTickRequest, db: AsyncSession = Depends(get_db)):
    """Monthly world tick — Society Events per faction + Event Crafter world event."""
    res = await db.execute(
        select(Faction).where(Faction.campaign_id == req.campaign_id).order_by(Faction.name)
    )
    factions = list(res.scalars())

    faction_events = []
    for f in factions:
        event = _pick(SOCIETY_EVENTS)
        turn = FactionTurn(
            id=uuid.uuid4(),
            faction_id=f.id,
            action_type="world_tick",
            description=f"Society Event: {event}",
            outcome="",
            created_at=datetime.utcnow(),
        )
        db.add(turn)
        faction_events.append({
            "faction_id": str(f.id),
            "faction_name": f.name,
            "tier": f.tier,
            "income": f.income,
            "event": event,
        })

    world_event = _pick(WORLD_EVENT_TYPES)
    await db.commit()

    description = None
    if req.ai_expand:
        sys_info = get_system(req.system)
        if faction_events:
            faction_lines = "\n".join(
                f"- {e['faction_name']} (Tier {e['tier']}): {e['event']}"
                for e in faction_events
            )
        else:
            faction_lines = "No active factions."
        prompt = (
            f"Monthly world tick for a solo {sys_info.name} campaign.\n\n"
            f"Faction events this month:\n{faction_lines}\n\n"
            f"World event: {world_event}\n\n"
            "Write a brief referee note (3-5 sentences) summarizing these events as coherent "
            "off-screen activity. Weave them into a single evocative paragraph — do not list "
            "them mechanically. Make it feel like a living world the PC is part of."
        )
        description = await ollama.generate(prompt, system=sys_info.system_prompt(), model=req.model)

    return {
        "faction_events": faction_events,
        "world_event": world_event,
        "description": description,
    }
