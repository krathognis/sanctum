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

## Backlog / Under Consideration

- [?] Ambient audio hooks (link scene type to audio triggers in Foundry)
- [?] Web character sheet UI (standalone from Foundry, for mobile use)
- [?] Export: session summary → formatted PDF or markdown
- [?] Import: hex_crawl world data → Obsidian vault + Foundry scenes
- [?] SWN sector generator integration
- [?] OSRIC 3.0 — update rules module when released
