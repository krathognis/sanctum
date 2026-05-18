# Sanctum — Roadmap

## Status legend
- [x] Done
- [-] In progress
- [ ] Planned
- [?] Under consideration

---

## Phase 1 — Scaffold (complete)

- [x] Project structure and git repo
- [x] FastAPI backend skeleton with CORS
- [x] Ollama async client (generate + chat + model list)
- [x] Obsidian vault R/W service (frontmatter-aware)
- [x] Per-system rules modules: OSE, DCC, SWN/WWN, FGG, ARS
- [x] OSRIC 3.0 placeholder module
- [x] AI expansion endpoints: scene, NPC, location, freeform query
- [x] Lore endpoints: list, read, write, search, AI-generate with review flag
- [x] Rules endpoints: dice roller (XdY+Z), system info, rules query
- [x] Session endpoints: start, current state, journal, threads, party (in-memory)
- [x] Foundry VTT module: AI panel sidebar, lore browser, scene/NPC context menus
- [x] `window.Sanctum` API helper for macros
- [x] Obsidian vault template: NPC, location, session, faction templates
- [x] Rules index pages for all systems
- [x] Docker compose for backend

---

## Phase 2 — Data Persistence (complete)

- [x] Wire session/party/character storage to PostgreSQL (tower.local)
- [x] SQLAlchemy async models: Campaign, Character, GameSession, Thread, JournalEntry
- [x] Migration tooling (Alembic) — initial migration in alembic/versions/0001
- [x] Character CRUD with full stat block (abilities, saves, HP, inventory, XP, spells)
- [x] Retainer / hireling tracking (retainer_of_id, morale, wage)
- [x] Session history log (persisted, searchable by campaign)
- [x] Multi-campaign support (campaigns as top-level namespace)
- [x] Dedicated /campaigns, /characters, /sessions routers replacing in-memory store

---

## Phase 3 — Maps & VTT Integration

- [x] Deploy Foundry module to tower.local (`/mnt/foundry/FountryVTT/Data/modules/sanctum/`)
- [x] Hex overland map scene creator (pointy-top / flat-top, configurable size)
- [x] Alt+click hex to look up or create vault location note with AI expand
- [x] AI handout generator — Location, NPC, Item, Rumor, Document, Faction
- [x] Handout → Foundry JournalEntry + optional Obsidian vault write
- [x] Map sync: push Foundry Note pins → vault stubs; pull vault locations → map pins
- [x] `/ai/handout` backend endpoint with per-type prompt templates
- [x] Dungeon / settlement / battle / wilderness scene templates (SceneTemplates dialog)
- [x] Hex exploration state tracking — HexMap + HexCell models, CRUD, /maps router, migration 0002
- [ ] Import hex_crawl tile assets into Foundry scenes

---

## Phase 4 — AI Expansion (complete)

- [x] Context injection: active session + party pulled from DB into AI system prompt (opt-in via campaign_id)
- [x] Random tables: OSE, DCC, SWN, FGG, generic — dungeon dressing, encounters, treasure, rumors, NPC motivation, reaction with optional AI flavor
- [x] Vault context: keyword-search relevant NPC/location notes injected into AI prompts (`build_vault_context`)
- [x] Dialog generator: multi-turn NPC conversation panel, stateless history, persona from vault note, Save to Journal
- [x] Encounter builder: `/ai/encounter` endpoint — dungeon level, terrain, party size/level
- [x] Treasure generator: `/ai/treasure` endpoint — room/hoard/personal/cache/incidental with AI description
- [x] AI lore review queue: list all `pending_review: true` notes, approve/edit/reject in Foundry; badge on Journal header
- [x] Model selector per request (model param on expand/dialog/encounter endpoints)
- [ ] Wandering monster tables: per-system, per-terrain (data files only, endpoint exists)
- [ ] OSRIC 3.0 — update module when rules are released

---

## Phase 5 — Campaign Tools (complete)

- [x] Faction tracker: Faction/Asset/Turn DB models, CRUD API, Foundry panel with HP bars and turn log
- [x] Thread / quest tracker: ThreadEvent model, event log API, Foundry timeline panel with open/close/branch
- [x] NPC relationship graph: NPCRelationship DB model, canvas graph in Foundry, add/edit/delete UI
- [x] XP and leveling assistant: `/characters/{id}/award-xp`, per-system XP tables, level-up detection, Foundry panel
- [x] Reaction and morale roll assistant: `/rules/reaction`, `/rules/morale` — 2d6 with optional AI flavor
- [x] Calendar / time tracker: CalendarState DB model, advance time/days, rations, light tracking, Foundry panel
- [x] `/rules/xp-table` endpoint — per-system/class XP thresholds for all supported systems
- [x] Obsidian Templater integration: template files for NPC/Location/Session/Faction/Item/Quest; `POST /vault-templates/init` writes to vault; `POST /vault-templates/from-template` creates stubs

---

## Phase 6 — Oracle & Solo Tools (complete)

- [x] Mythic GME oracle: OracleState DB model, Fate Check (d100 vs odds+chaos), Scene Check, Random Event (focus+meaning tables), chaos factor tracker, Foundry panel (⚄ Oracle in Journal header)
- [x] Reaction roll assistant: `/rules/reaction` — 2d6 with optional AI flavor *(moved from Phase 5)*
- [x] Morale roll assistant: `/rules/morale` — 2d6 with optional AI flavor *(moved from Phase 5)*
- [x] Note: official foundryvtt-mythic-gme module incompatible with Foundry 14; Sanctum oracle is the working replacement

---

## Phase 7 — OSE / OSE Advanced Focus (complete)

- [x] OSE Advanced Fantasy as distinct system (`ose_advanced`) — separate system prompt, tone, class list
- [x] Full OSE class data: all 7 standard classes with HD, saves, XP, armor, weapons, special abilities
- [x] OSE Advanced classes (Carcass Crawler): Acrobat, Assassin, Barbarian, Bard, Druid, Illusionist, Knight, Paladin, Ranger + new races (Gnome, Half-Elf, Half-Orc)
- [x] `GET /rules/classes?system=ose|ose_advanced` — full class reference with saves, HD, XP
- [x] `GET /rules/dungeon-procedures` — OSE turn procedures and light source data
- [x] Expanded OSE random tables: wandering monsters by dungeon level (1-2, 3-4, 5-6, 7+) and terrain (forest, hills, swamp, road); room contents; doors; traps
- [x] Dungeon Tracker Foundry panel: turn counter, light source tracker (torch/lantern/candle), wandering check (d6), rest reminder, OSE procedure reference
- [x] OSE system prompt expanded: THAC0, all five saves, turn procedure, light, surprise, encounter distance, reaction table
- [x] OSE Advanced system prompt: class-aware tone, same mechanics, expanded class roster
- [x] XP tables: all OSE and OSE Advanced classes with correct per-level thresholds
- [x] `ose_advanced` added to Foundry module system selector

---

## Phase 8 — World Generation & Overland (planned)

### Source stack (design reference)
- **Mythic GME 2e** — Fate Check, Scene Check, Random Event, chaos factor (already implemented Phase 6)
- **Mythic Variations 1 & 2** — Detail Check, Behavior Check, complex questions; Detail Check Revisited (Vol 56) integrates with 2e
- **Adventure Crafter** — adventure arc generation (Themes, PlotPoints, Characters, Turning Points)
- **Location Crafter** — fills individual hex/dungeon locations with Purpose, Focus, descriptors, NPCs, features
- **Mythic Magazine Vol 49 — Society Crafter** — faction/civilization setup: origin, productivity, culture, covenants, defense, Society Events table
- **Mythic Magazine Vol 60 — Fantasy World Crafter** — world-level setup: sub-genre, mythology, Central Society (calls Society Crafter), magic, monsters, threats; World Meaning Table, Adventure Seeds
- **Mythic Magazine Vol 61 — City Crafter** — settlement level: City Identity, five Districts, City Map, City Events, four Landmarks
- **Mythic Magazine Vol 63 — Campaign Crafter** — campaign arc: Hook, End Goal, Running Influences, Crucial Characters, Grand Conclusion; includes Rivals system
- **Mythic Magazine Vol 25** — Handling Long Journeys: Journey Segmentation, Journey Check Table, Journey Events Elements
- **Mythic Magazine Vol 51/62 — Event Crafter Collections** — Fantasy Treasure, Mercenary Missions, Quest Waypoints (Vol 62); Conspiracy, Creature Feature, Catastrophe (Vol 51)
- **Mythic Magazine Vol 56 — Detail Check Revisited** — integrates Variations II Detail Check with GME 2e chaos factor
- **Mythic Magazine Vol 61 — Degrees of Fate** — 5-level Yes/No oracle vs binary Fate Check
- **SYWTBAGM (Justin Alexander)** — node-based scenario design (structural connectivity layer); failure clock; 4-watch hexcrawl running sheet; 12-mile hex alternative; comprehensive hexmap/dungeon symbol sets
- **Justin Alexander Hexcrawl Series** — thealexandrian.net; hexcrawl procedures, navigation, encounter distance, watch structure
- **Dolmenwood Campaign Book (Necrotic Gnome)** — weather tables (encoded: `backend/data/tables/weather.json`); getting lost procedures; foraging; OSE-compatible wilderness procedures; Seasons & Unseasons

### Planned features

#### Oracle enhancements
- [x] Detail Check Revisited (Vol 56): Detail Focus table wired to chaos factor in MythicOracle panel (`POST /oracle/{id}/detail-check`)
- [x] Degrees of Fate (Vol 61): 5-level oracle mode toggle in MythicOracle panel (`POST /oracle/{id}/degrees-check`)

#### World / campaign setup endpoints
- [x] `POST /world/setup` — Fantasy World Crafter (sub-genre, mythology, magic, threats, tone + AI overview + seed)
- [x] `POST /world/society` — Society Crafter (origin, productivity, defense, culture, current event + AI expansion)
- [x] `POST /world/settlement` — City Crafter (identity, 5 districts, 4 landmarks + AI names + rumour hook)
- [x] `POST /world/campaign` — Campaign Crafter (hook, goal, 2 influences, rival + AI opening scene)
- [x] WorldBuilder Foundry panel — tabbed UI (World / Society / Settlement / Campaign), seed input, Save to Journal

#### Overland & travel
- [x] Journey Tracker Foundry panel — per-watch travel procedure (Vol 25): watch counter, Journey Check, Journey Events, weather roll, getting lost
- [x] `POST /rules/weather` — 2d6 weather roll from Dolmenwood tables with I/V/W effects; optional AI flavor
- [x] Wandering monster tables: mountains, coast, desert, plains added to `data/tables/ose.json`
- [x] `POST /world/tick` — monthly world tick: Society Events roll per faction, Event Crafter Collection roll, faction turn advancement; Tick tab in WorldBuilder panel
- [x] Wandering monster tables: forest, hills, swamp, road terrain entries complete

#### Dungeon
- [x] Failure Clock field in DungeonTracker panel (optional countdown; configurable max; AI-flavored zero event)
- [x] Encounter check mode toggle: d6 (OSE default 1-in-6) vs d8 (SYWTBAGM 1-in-8) in DungeonTracker settings
- [ ] Dungeon node map: adjacency list on dungeon record (node IDs + connections) for Location Crafter context injection

#### Data & DB extensions
- [ ] NarrativeCharacter DB table — Mythic GME cast list (name, role, status, thread associations)
- [ ] Settlement DB entity — links hex → faction, stores City Crafter output
- [ ] Dungeon DB extended fields — cross-section layout, dungeon tags, faction ecology
- [ ] Faction DB extended fields — problem, goal, domain_title, society_events_table reference

---

## Backlog / Under Consideration

- [?] Ambient audio hooks (link scene type to audio triggers in Foundry)
- [?] Web character sheet UI (standalone from Foundry, for mobile use)
- [?] Export: session summary → formatted PDF or markdown
- [?] Import: hex_crawl world data → Obsidian vault + Foundry scenes
- [?] SWN sector generator integration
- [?] OSRIC 3.0 — update rules module when released
- [?] Alexander Hexcrawl series procedures — navigation rules, hex turn structure, pointcrawl variant
