"""Mythic GME 2e oracle — Fate Check, Scene Check, Random Event, Chaos tracking."""
import random
import uuid
from datetime import datetime
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from db import get_db
from db.models import OracleState

router = APIRouter()

# ---------------------------------------------------------------------------
# Mythic GME 2e tables
# ---------------------------------------------------------------------------

# Fate Check odds → base probability (%)
ODDS = {
    "impossible":    5,
    "no_way":       15,
    "very_unlikely": 25,
    "unlikely":     35,
    "fifty_fifty":  50,
    "somewhat_likely": 65,
    "likely":       75,
    "very_likely":  85,
    "near_certain": 90,
    "has_to_be":    95,
}

# Chaos modifier to probability (chaos 1–9, index 0–8)
# Each step ±5% from 50/50 baseline shift
CHAOS_MOD = [-20, -15, -10, -5, 0, +5, +10, +15, +20]  # chaos 1–9

# Random Event Focus (d100)
EVENT_FOCUS = [
    (1,  7,  "Remote Event",       "Something unrelated to current threads intrudes."),
    (8, 28,  "NPC Action",         "An NPC takes an unexpected action."),
    (29, 35, "Introduce NPC",      "A new NPC enters the scene."),
    (36, 45, "Move Toward Thread", "Progress is made toward an existing thread."),
    (46, 52, "Move Away from Thread", "Something moves a thread further from resolution."),
    (53, 55, "Close Thread",       "An existing thread is unexpectedly resolved."),
    (56, 67, "PC Negative",        "Something bad happens to the player character."),
    (68, 75, "PC Positive",        "Something good happens to the player character."),
    (76, 83, "Ambiguous Event",    "An unclear event occurs; interpret freely."),
    (84, 92, "New NPC",            "A new NPC is introduced with significance."),
    (93,100, "NPC Negative",       "Something bad happens to an NPC."),
]

# Meaning tables — Action (d100) and Subject (d100)
ACTION_WORDS = [
    "Abandon","Activate","Adapt","Afflict","Agree","Aid","Ambush","Attack","Bargain",
    "Betray","Block","Break","Build","Chase","Communicate","Confuse","Create","Decrease",
    "Delay","Destroy","Discover","Dispute","Dominate","Drain","Embrace","Encourage",
    "Endure","Escape","Expose","Fail","Follow","Forsake","Guard","Guide","Harm",
    "Heal","Hide","Hinder","Ignore","Imprison","Increase","Infiltrate","Injure",
    "Inspect","Irritate","Journey","Kill","Lead","Lie","Manipulate","Negotiate",
    "Oppose","Overpower","Persevere","Possess","Pursue","Reduce","Release","Rescue",
    "Resist","Restore","Reveal","Risk","Rob","Ruin","Search","Separate","Spy",
    "Steal","Stop","Strengthen","Struggle","Support","Suppress","Threaten","Transform",
    "Travel","Trick","Trust","Unite","Upset","Use","Weaken","Withdraw","Work",
    "Wound","Abandon","Activate","Adapt","Afflict","Agree","Aid","Ambush","Attack",
    "Bargain","Betray","Block","Break","Build","Chase","Communicate",
]

SUBJECT_WORDS = [
    "A burden","A dispute","A dream","A enemy","A friend","A goal","A group",
    "A hidden truth","A journey","A key","A leader","A location","A message",
    "A mission","A mystery","A need","A object","A opportunity","A organization",
    "A path","A plan","A plot","A power","A problem","A relationship","A resource",
    "A reward","A rival","A secret","A skill","A stranger","A strength","A struggle",
    "A threat","A trap","A treasure","A weakness","Adventure","Anger","Animal",
    "Attack","Balance","Battle","Belief","Chaos","Commerce","Community","Conflict",
    "Control","Danger","Death","Deception","Defense","Discovery","Disease","Distance",
    "Dream","Energy","Environment","Evil","Failure","Fame","Fear","Food","Freedom",
    "Future","Hardship","History","Home","Honor","Hope","Hostility","Hunt","Identity",
    "Illness","Information","Injury","Innocence","Knowledge","Law","Life","Loss",
    "Love","Loyalty","Magic","Military","Money","Mysticism","Nature","News","Pain",
    "Past","Peace","Politics","Power","Protection","Pursuit","Randomness","Reason",
]


def _fate_threshold(odds_key: str, chaos: int) -> int:
    base = ODDS.get(odds_key, 50)
    mod = CHAOS_MOD[max(0, min(8, chaos - 1))]
    return max(1, min(99, base + mod))


def _fate_check(odds_key: str, chaos: int, question: str = "") -> dict:
    threshold = _fate_threshold(odds_key, chaos)
    roll = random.randint(1, 100)
    yes = roll <= threshold

    exceptional = False
    if yes and roll <= max(1, threshold // 5):
        exceptional = True
    elif not yes and roll >= min(99, threshold + (100 - threshold) * 4 // 5):
        exceptional = True

    # Check for random event (doubles ≤ chaos factor)
    d1, d2 = roll // 10, roll % 10
    random_event = (d1 == d2) and (roll // 11 <= chaos)

    answer = ("Exceptional Yes" if (yes and exceptional) else
              "Yes" if yes else
              "Exceptional No" if exceptional else "No")

    return {
        "question": question,
        "odds": odds_key,
        "chaos_factor": chaos,
        "threshold": threshold,
        "roll": roll,
        "answer": answer,
        "yes": yes,
        "exceptional": exceptional,
        "random_event_triggered": random_event,
    }


def _scene_check(chaos: int) -> dict:
    roll = random.randint(1, 10)
    if roll > chaos:
        outcome = "as_expected"
        desc = "The scene proceeds as envisioned."
    elif roll == chaos:
        outcome = "interrupted"
        desc = "The scene is interrupted — something unexpected happens before it can begin."
    else:
        outcome = "altered"
        desc = "The scene is altered — the setup is different from what was expected."
    return {"roll": roll, "chaos_factor": chaos, "outcome": outcome, "description": desc}


# Detail Focus table (d10) — Detail Check Revisited, Mythic Magazine Vol 56
DETAIL_FOCUS = [
    "Visual — something notable to see: colour, light, shape, movement",
    "Auditory — a sound or conspicuous silence",
    "Olfactory / tactile — smell, taste, or texture",
    "Spatial — layout, scale, distance, or proximity",
    "Atmospheric — mood, emotional tone, or ambient tension",
    "Creature / person — behaviour, expression, or appearance",
    "Object / item — condition, apparent purpose, or origin",
    "Temporal — age, history, or evidence of recent change",
    "Structural — construction, materials, or state of repair",
    "Incongruous — something that does not fit; a contradiction",
]


def _detail_check(chaos: int) -> dict:
    """Detail Check Revisited (Vol 56): asks 'what detail stands out?'
    Higher chaos = more unusual or contradictory detail focus."""
    focus_roll = random.randint(1, 10)
    # At high chaos, bias toward incongruous / atmospheric
    if chaos >= 7 and random.randint(1, 6) == 1:
        focus_roll = random.choice([5, 10])
    focus = DETAIL_FOCUS[focus_roll - 1]
    action = ACTION_WORDS[random.randint(0, len(ACTION_WORDS) - 1)]
    subject = SUBJECT_WORDS[random.randint(0, len(SUBJECT_WORDS) - 1)]
    return {
        "chaos_factor": chaos,
        "focus_roll": focus_roll,
        "focus": focus,
        "action": action,
        "subject": subject,
        "meaning": f"{action} / {subject}",
    }


def _degrees_of_fate(odds_key: str, chaos: int, question: str = "") -> dict:
    """Degrees of Fate (Vol 61): 5-level outcome instead of binary Yes/No.
    Bands: Absolute Yes | Yes | Maybe | No | Absolute No"""
    threshold = _fate_threshold(odds_key, chaos)
    roll = random.randint(1, 100)

    abs_yes_ceil = max(1, int(threshold * 0.4))
    maybe_ceil   = min(99, threshold + max(1, int((100 - threshold) * 0.12)))
    no_ceil      = min(99, threshold + max(1, int((100 - threshold) * 0.65)))

    if roll <= abs_yes_ceil:
        degree = "Absolute Yes"
        yes = True
    elif roll <= threshold:
        degree = "Yes"
        yes = True
    elif roll <= maybe_ceil:
        degree = "Maybe"
        yes = None
    elif roll <= no_ceil:
        degree = "No"
        yes = False
    else:
        degree = "Absolute No"
        yes = False

    d1, d2 = roll // 10, roll % 10
    random_event = (d1 == d2) and (roll // 11 <= chaos)

    return {
        "question": question,
        "odds": odds_key,
        "chaos_factor": chaos,
        "threshold": threshold,
        "roll": roll,
        "degree": degree,
        "yes": yes,
        "random_event_triggered": random_event,
    }


def _random_event() -> dict:
    focus_roll = random.randint(1, 100)
    focus = next(
        ({"focus": f, "description": d} for lo, hi, f, d in EVENT_FOCUS if lo <= focus_roll <= hi),
        {"focus": "Ambiguous Event", "description": "Interpret freely."}
    )
    action = ACTION_WORDS[random.randint(0, len(ACTION_WORDS) - 1)]
    subject = SUBJECT_WORDS[random.randint(0, len(SUBJECT_WORDS) - 1)]
    return {
        "focus_roll": focus_roll,
        "focus": focus["focus"],
        "focus_description": focus["description"],
        "action": action,
        "subject": subject,
        "meaning": f"{action} / {subject}",
    }


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

class OracleInit(BaseModel):
    campaign_id: uuid.UUID
    chaos_factor: int = 5


class FateCheckRequest(BaseModel):
    odds: str = "fifty_fifty"
    question: str = ""
    adjust_chaos: Optional[int] = None   # manually set chaos after check


class SceneCheckRequest(BaseModel):
    adjust_chaos: Optional[int] = None


@router.post("/", status_code=201)
async def init_oracle(body: OracleInit, db: AsyncSession = Depends(get_db)):
    existing = await _get(db, body.campaign_id)
    if existing:
        raise HTTPException(status_code=409, detail="Oracle already initialised for this campaign")
    state = OracleState(
        id=uuid.uuid4(),
        campaign_id=body.campaign_id,
        chaos_factor=max(1, min(9, body.chaos_factor)),
        scene_number=1,
        log=[],
    )
    db.add(state)
    await db.commit()
    await db.refresh(state)
    return _out(state)


@router.get("/{campaign_id}")
async def get_oracle(campaign_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    state = await _get(db, campaign_id)
    if not state:
        raise HTTPException(status_code=404, detail="Oracle not initialised for this campaign")
    return _out(state)


@router.patch("/{campaign_id}/chaos")
async def set_chaos(campaign_id: uuid.UUID, chaos_factor: int, db: AsyncSession = Depends(get_db)):
    state = await _get(db, campaign_id)
    if not state:
        raise HTTPException(status_code=404, detail="Oracle not found")
    state.chaos_factor = max(1, min(9, chaos_factor))
    await db.commit()
    await db.refresh(state)
    return _out(state)


@router.post("/{campaign_id}/fate-check")
async def fate_check(campaign_id: uuid.UUID, body: FateCheckRequest, db: AsyncSession = Depends(get_db)):
    state = await _get(db, campaign_id)
    if not state:
        raise HTTPException(status_code=404, detail="Oracle not found")

    result = _fate_check(body.odds, state.chaos_factor, body.question)

    if body.adjust_chaos is not None:
        state.chaos_factor = max(1, min(9, body.adjust_chaos))

    log = list(state.log or [])
    log.append({"type": "fate", "ts": datetime.utcnow().isoformat(), **result})
    state.log = log[-50:]   # keep last 50 entries

    await db.commit()
    await db.refresh(state)
    return {**result, "chaos_factor": state.chaos_factor}


@router.post("/{campaign_id}/scene-check")
async def scene_check(campaign_id: uuid.UUID, body: SceneCheckRequest, db: AsyncSession = Depends(get_db)):
    state = await _get(db, campaign_id)
    if not state:
        raise HTTPException(status_code=404, detail="Oracle not found")

    result = _scene_check(state.chaos_factor)
    state.scene_number += 1

    if body.adjust_chaos is not None:
        state.chaos_factor = max(1, min(9, body.adjust_chaos))

    log = list(state.log or [])
    log.append({"type": "scene", "ts": datetime.utcnow().isoformat(), "scene": state.scene_number - 1, **result})
    state.log = log[-50:]

    await db.commit()
    await db.refresh(state)
    return {**result, "scene_number": state.scene_number - 1, "next_scene": state.scene_number, "chaos_factor": state.chaos_factor}


@router.post("/{campaign_id}/random-event")
async def random_event(campaign_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    state = await _get(db, campaign_id)
    if not state:
        raise HTTPException(status_code=404, detail="Oracle not found")

    result = _random_event()

    log = list(state.log or [])
    log.append({"type": "event", "ts": datetime.utcnow().isoformat(), **result})
    state.log = log[-50:]
    await db.commit()

    return result


@router.post("/{campaign_id}/detail-check")
async def detail_check(campaign_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    state = await _get(db, campaign_id)
    if not state:
        raise HTTPException(status_code=404, detail="Oracle not found")

    result = _detail_check(state.chaos_factor)

    log = list(state.log or [])
    log.append({"type": "detail", "ts": datetime.utcnow().isoformat(), **result})
    state.log = log[-50:]
    await db.commit()

    return result


class DegreesCheckRequest(BaseModel):
    odds: str = "fifty_fifty"
    question: str = ""


@router.post("/{campaign_id}/degrees-check")
async def degrees_check(campaign_id: uuid.UUID, body: DegreesCheckRequest, db: AsyncSession = Depends(get_db)):
    state = await _get(db, campaign_id)
    if not state:
        raise HTTPException(status_code=404, detail="Oracle not found")

    result = _degrees_of_fate(body.odds, state.chaos_factor, body.question)

    log = list(state.log or [])
    log.append({"type": "degrees", "ts": datetime.utcnow().isoformat(), **result})
    state.log = log[-50:]

    if result["random_event_triggered"]:
        event = _random_event()
        log.append({"type": "event", "ts": datetime.utcnow().isoformat(), **event})
        state.log = log[-50:]
        result["random_event"] = event

    await db.commit()
    await db.refresh(state)
    return {**result, "chaos_factor": state.chaos_factor}


@router.get("/{campaign_id}/log")
async def get_log(campaign_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    state = await _get(db, campaign_id)
    if not state:
        raise HTTPException(status_code=404, detail="Oracle not found")
    return {"log": list(reversed(state.log or []))}


@router.delete("/{campaign_id}/log", status_code=204)
async def clear_log(campaign_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    state = await _get(db, campaign_id)
    if not state:
        raise HTTPException(status_code=404, detail="Oracle not found")
    state.log = []
    await db.commit()


async def _get(db: AsyncSession, campaign_id: uuid.UUID) -> OracleState | None:
    result = await db.execute(select(OracleState).where(OracleState.campaign_id == campaign_id))
    return result.scalar_one_or_none()


def _out(s: OracleState) -> dict:
    return {
        "campaign_id": str(s.campaign_id),
        "chaos_factor": s.chaos_factor,
        "scene_number": s.scene_number,
        "log_count": len(s.log or []),
    }
