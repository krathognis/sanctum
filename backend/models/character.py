from pydantic import BaseModel, Field
from typing import Any


class AbilityScores(BaseModel):
    strength: int = 10
    intelligence: int = 10
    wisdom: int = 10
    dexterity: int = 10
    constitution: int = 10
    charisma: int = 10


class Character(BaseModel):
    id: str
    name: str
    player: str = "solo"
    system: str = "ose"
    character_class: str = ""
    race: str = ""
    level: int = 1
    xp: int = 0
    hp_current: int = 0
    hp_max: int = 0
    ac: int = 9
    abilities: AbilityScores = Field(default_factory=AbilityScores)
    inventory: list[str] = Field(default_factory=list)
    gold: float = 0.0
    notes: str = ""
    extra: dict[str, Any] = Field(default_factory=dict)


class CharacterCreate(BaseModel):
    name: str
    system: str = "ose"
    character_class: str = ""
    race: str = ""
    level: int = 1
    hp_max: int = 0
    abilities: AbilityScores = Field(default_factory=AbilityScores)
