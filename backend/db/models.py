import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import ForeignKey, Integer, Float, Boolean, Text, DateTime, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db import Base


class Campaign(Base):
    __tablename__ = "campaigns"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(200))
    system: Mapped[str] = mapped_column(String(20), default="ose")
    description: Mapped[str] = mapped_column(Text, default="")
    vault_subfolder: Mapped[str] = mapped_column(String(200), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    characters: Mapped[list["Character"]] = relationship(back_populates="campaign", cascade="all, delete-orphan")
    sessions: Mapped[list["GameSession"]] = relationship(back_populates="campaign", cascade="all, delete-orphan", order_by="GameSession.session_number")
    threads: Mapped[list["Thread"]] = relationship(back_populates="campaign", cascade="all, delete-orphan")


class Character(Base):
    __tablename__ = "characters"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    campaign_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("campaigns.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(200))
    player: Mapped[str] = mapped_column(String(100), default="solo")
    character_class: Mapped[str] = mapped_column(String(100), default="")
    race: Mapped[str] = mapped_column(String(100), default="")
    level: Mapped[int] = mapped_column(Integer, default=1)
    xp: Mapped[int] = mapped_column(Integer, default=0)
    xp_next: Mapped[int] = mapped_column(Integer, default=0)
    hp_current: Mapped[int] = mapped_column(Integer, default=0)
    hp_max: Mapped[int] = mapped_column(Integer, default=0)
    ac: Mapped[int] = mapped_column(Integer, default=9)
    # Ability scores
    strength: Mapped[int] = mapped_column(Integer, default=10)
    intelligence: Mapped[int] = mapped_column(Integer, default=10)
    wisdom: Mapped[int] = mapped_column(Integer, default=10)
    dexterity: Mapped[int] = mapped_column(Integer, default=10)
    constitution: Mapped[int] = mapped_column(Integer, default=10)
    charisma: Mapped[int] = mapped_column(Integer, default=10)
    # Saving throws (labelled for OSE/AD&D; reinterpreted per system via `extra`)
    save_death: Mapped[int] = mapped_column(Integer, default=0)
    save_wands: Mapped[int] = mapped_column(Integer, default=0)
    save_paralysis: Mapped[int] = mapped_column(Integer, default=0)
    save_breath: Mapped[int] = mapped_column(Integer, default=0)
    save_spells: Mapped[int] = mapped_column(Integer, default=0)
    # Resources
    gold: Mapped[float] = mapped_column(Float, default=0.0)
    inventory: Mapped[list] = mapped_column(JSONB, default=list)
    spells: Mapped[dict] = mapped_column(JSONB, default=dict)
    special_abilities: Mapped[list] = mapped_column(JSONB, default=list)
    # Retainer support
    is_retainer: Mapped[bool] = mapped_column(Boolean, default=False)
    retainer_of_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("characters.id"), nullable=True)
    morale: Mapped[int] = mapped_column(Integer, default=7)
    wage: Mapped[float] = mapped_column(Float, default=0.0)
    # Status and overflow
    status: Mapped[str] = mapped_column(String(20), default="active")  # active | dead | retired | missing
    notes: Mapped[str] = mapped_column(Text, default="")
    extra: Mapped[dict] = mapped_column(JSONB, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    campaign: Mapped["Campaign"] = relationship(back_populates="characters")
    retainer_of: Mapped[Optional["Character"]] = relationship(remote_side="Character.id", foreign_keys=[retainer_of_id])
    retainers: Mapped[list["Character"]] = relationship(back_populates="retainer_of", foreign_keys=[retainer_of_id])


class GameSession(Base):
    __tablename__ = "sessions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    campaign_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("campaigns.id", ondelete="CASCADE"))
    session_number: Mapped[int] = mapped_column(Integer, default=1)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    ended_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    location: Mapped[str] = mapped_column(String(200), default="")
    scene: Mapped[str] = mapped_column(Text, default="")
    notes: Mapped[str] = mapped_column(Text, default="")
    xp_awarded: Mapped[int] = mapped_column(Integer, default=0)
    gold_recovered: Mapped[float] = mapped_column(Float, default=0.0)
    # UUIDs of characters present this session (denormalized for speed)
    party_snapshot: Mapped[list] = mapped_column(JSONB, default=list)

    campaign: Mapped["Campaign"] = relationship(back_populates="sessions")
    journal_entries: Mapped[list["JournalEntry"]] = relationship(back_populates="session", cascade="all, delete-orphan", order_by="JournalEntry.created_at")
    threads_opened: Mapped[list["Thread"]] = relationship(back_populates="opened_in_session", foreign_keys="Thread.opened_in_session_id")
    threads_closed: Mapped[list["Thread"]] = relationship(back_populates="closed_in_session", foreign_keys="Thread.closed_in_session_id")


class JournalEntry(Base):
    __tablename__ = "journal_entries"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("sessions.id", ondelete="CASCADE"))
    text: Mapped[str] = mapped_column(Text)
    tags: Mapped[list] = mapped_column(JSONB, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    session: Mapped["GameSession"] = relationship(back_populates="journal_entries")


class Thread(Base):
    __tablename__ = "threads"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    campaign_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("campaigns.id", ondelete="CASCADE"))
    title: Mapped[str] = mapped_column(String(500))
    status: Mapped[str] = mapped_column(String(20), default="open")  # open | closed
    opened_in_session_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("sessions.id"), nullable=True)
    closed_in_session_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("sessions.id"), nullable=True)
    notes: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    campaign: Mapped["Campaign"] = relationship(back_populates="threads")
    opened_in_session: Mapped[Optional["GameSession"]] = relationship(back_populates="threads_opened", foreign_keys=[opened_in_session_id])
    closed_in_session: Mapped[Optional["GameSession"]] = relationship(back_populates="threads_closed", foreign_keys=[closed_in_session_id])


class Faction(Base):
    __tablename__ = "factions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    campaign_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("campaigns.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(200))
    category: Mapped[str] = mapped_column(String(50), default="neutral")  # military/criminal/religious/political/neutral
    hp_current: Mapped[int] = mapped_column(Integer, default=4)
    hp_max: Mapped[int] = mapped_column(Integer, default=4)
    income: Mapped[int] = mapped_column(Integer, default=1)       # FacCreds per turn
    experience: Mapped[int] = mapped_column(Integer, default=0)
    tier: Mapped[int] = mapped_column(Integer, default=1)
    goal: Mapped[str] = mapped_column(Text, default="")
    vault_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    notes: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    assets: Mapped[list["FactionAsset"]] = relationship(back_populates="faction", cascade="all, delete-orphan")
    turns: Mapped[list["FactionTurn"]] = relationship(back_populates="faction", cascade="all, delete-orphan")


class FactionAsset(Base):
    __tablename__ = "faction_assets"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    faction_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("factions.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(200))
    asset_type: Mapped[str] = mapped_column(String(20), default="wealth")  # military/cunning/wealth
    cost: Mapped[int] = mapped_column(Integer, default=1)
    hp_current: Mapped[int] = mapped_column(Integer, default=1)
    hp_max: Mapped[int] = mapped_column(Integer, default=1)
    attack_bonus: Mapped[int] = mapped_column(Integer, default=0)
    counter_bonus: Mapped[int] = mapped_column(Integer, default=0)
    location: Mapped[str] = mapped_column(String(200), default="")
    notes: Mapped[str] = mapped_column(Text, default="")

    faction: Mapped["Faction"] = relationship(back_populates="assets")


class FactionTurn(Base):
    __tablename__ = "faction_turns"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    faction_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("factions.id", ondelete="CASCADE"))
    session_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True)
    action_type: Mapped[str] = mapped_column(String(50), default="")
    description: Mapped[str] = mapped_column(Text, default="")
    outcome: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    faction: Mapped["Faction"] = relationship(back_populates="turns")


class NPCRelationship(Base):
    __tablename__ = "npc_relationships"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    campaign_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("campaigns.id", ondelete="CASCADE"))
    from_path: Mapped[str] = mapped_column(String(500))   # vault note path of source NPC
    to_path: Mapped[str] = mapped_column(String(500))     # vault note path of target NPC
    relationship_type: Mapped[str] = mapped_column(String(50), default="neutral")  # ally/enemy/neutral/family/employer/rival
    strength: Mapped[int] = mapped_column(Integer, default=0)  # -3 (deep enmity) to +3 (deep bond)
    notes: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class CalendarState(Base):
    __tablename__ = "calendar_states"
    __table_args__ = (UniqueConstraint("campaign_id", name="uq_calendar_campaign"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    campaign_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("campaigns.id", ondelete="CASCADE"), unique=True)
    year: Mapped[int] = mapped_column(Integer, default=1)
    month: Mapped[int] = mapped_column(Integer, default=1)
    day: Mapped[int] = mapped_column(Integer, default=1)
    hour: Mapped[int] = mapped_column(Integer, default=8)
    calendar_name: Mapped[str] = mapped_column(String(100), default="Campaign Calendar")
    months: Mapped[list] = mapped_column(JSONB, default=lambda: [
        {"name": f"Month {i}", "days": 30} for i in range(1, 13)
    ])
    rations: Mapped[dict] = mapped_column(JSONB, default=dict)  # {character_id: days_remaining}
    light_hours: Mapped[float] = mapped_column(Float, default=6.0)


class ThreadEvent(Base):
    __tablename__ = "thread_events"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    thread_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("threads.id", ondelete="CASCADE"))
    session_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True)
    text: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class OracleState(Base):
    """Mythic GME oracle state per campaign."""
    __tablename__ = "oracle_states"
    __table_args__ = (UniqueConstraint("campaign_id", name="uq_oracle_campaign"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    campaign_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("campaigns.id", ondelete="CASCADE"), unique=True)
    chaos_factor: Mapped[int] = mapped_column(Integer, default=5)   # 1–9
    scene_number: Mapped[int] = mapped_column(Integer, default=1)
    log: Mapped[list] = mapped_column(JSONB, default=list)           # rolling history of checks


class HexMap(Base):
    __tablename__ = "hex_maps"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    campaign_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("campaigns.id", ondelete="CASCADE"))
    scene_name: Mapped[str] = mapped_column(String(200))
    hex_type: Mapped[int] = mapped_column(Integer, default=2)   # 2=pointy-top 3=flat-top
    hex_size: Mapped[int] = mapped_column(Integer, default=100)
    cols: Mapped[int] = mapped_column(Integer, default=20)
    rows: Mapped[int] = mapped_column(Integer, default=15)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    cells: Mapped[list["HexCell"]] = relationship(back_populates="hex_map", cascade="all, delete-orphan")


class HexCell(Base):
    __tablename__ = "hex_cells"
    __table_args__ = (UniqueConstraint("hex_map_id", "col", "row", name="uq_hex_cell_pos"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    hex_map_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("hex_maps.id", ondelete="CASCADE"))
    col: Mapped[int] = mapped_column(Integer)
    row: Mapped[int] = mapped_column(Integer)
    terrain: Mapped[str] = mapped_column(String(50), default="unknown")
    explored: Mapped[bool] = mapped_column(Boolean, default=False)
    has_feature: Mapped[bool] = mapped_column(Boolean, default=False)
    feature_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)  # dungeon | settlement | lair | etc.
    vault_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)   # linked Obsidian note
    notes: Mapped[str] = mapped_column(Text, default="")

    hex_map: Mapped["HexMap"] = relationship(back_populates="cells")
    dungeons: Mapped[list["Dungeon"]] = relationship(back_populates="hex_cell")


class Dungeon(Base):
    __tablename__ = "dungeons"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    campaign_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("campaigns.id", ondelete="CASCADE"))
    hex_cell_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("hex_cells.id"), nullable=True)
    name: Mapped[str] = mapped_column(String(200))
    dungeon_type: Mapped[str] = mapped_column(String(50), default="cave")  # cave/ruin/tomb/tower/keep
    level_range_min: Mapped[int] = mapped_column(Integer, default=1)
    level_range_max: Mapped[int] = mapped_column(Integer, default=3)
    faction_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("factions.id"), nullable=True)
    tags: Mapped[list] = mapped_column(JSONB, default=list)
    notes: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    rooms: Mapped[list["DungeonRoom"]] = relationship(back_populates="dungeon", cascade="all, delete-orphan", order_by="DungeonRoom.room_number")
    hex_cell: Mapped[Optional["HexCell"]] = relationship(back_populates="dungeons")


class DungeonRoom(Base):
    __tablename__ = "dungeon_rooms"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    dungeon_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("dungeons.id", ondelete="CASCADE"))
    room_number: Mapped[int] = mapped_column(Integer)
    description: Mapped[str] = mapped_column(Text, default="")
    connections: Mapped[list] = mapped_column(JSONB, default=list)  # list of room_number ints
    width_ft: Mapped[int] = mapped_column(Integer, default=20)
    length_ft: Mapped[int] = mapped_column(Integer, default=20)
    light: Mapped[str] = mapped_column(String(20), default="none")  # none/dim/lit
    terrain: Mapped[str] = mapped_column(String(50), default="stone")
    explored: Mapped[bool] = mapped_column(Boolean, default=False)
    contents_revealed: Mapped[bool] = mapped_column(Boolean, default=False)
    notes: Mapped[str] = mapped_column(Text, default="")

    dungeon: Mapped["Dungeon"] = relationship(back_populates="rooms")
    contents: Mapped[list["RoomContents"]] = relationship(back_populates="room", cascade="all, delete-orphan")


class RoomContents(Base):
    __tablename__ = "room_contents"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    room_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("dungeon_rooms.id", ondelete="CASCADE"))
    content_type: Mapped[str] = mapped_column(String(20))  # monster/trap/treasure/special/empty
    content_data: Mapped[dict] = mapped_column(JSONB, default=dict)
    revealed: Mapped[bool] = mapped_column(Boolean, default=False)

    room: Mapped["DungeonRoom"] = relationship(back_populates="contents")
