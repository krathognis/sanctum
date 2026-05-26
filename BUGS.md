# Sanctum — Bug & Fix Tracker

Audit date: 2026-05-17
Audited by: audit agent (67 tool calls, full codebase read)

---

## CRITICAL — breaks at runtime

### ~~C1 — hex-map.js: removed grid APIs (Foundry v13)~~ FIXED 2026-05-18
**Files:** `foundry-module/src/hex-map.js:76, 150`
**Blocks:** Alt+click hex feature entirely

- Line 76: `canvas.grid.getGridPositionFromPixels(pos.x, pos.y)` → v13 replacement is `canvas.grid.getOffset({x: pos.x, y: pos.y})` returning `{i, j}` (not an array)
- Line 150: `canvas.grid.getPixelsFromGridPosition(gx, gy)` → v13 replacement is `canvas.grid.getTopLeftPixels({i: gx, j: gy})` returning `{x, y}` (not an array)
- Destructuring patterns must also change: `const [gx, gy] = ...` → `const {i: gx, j: gy} = ...`

**Fix sketch:**
```js
// line 76
const {i: gx, j: gy} = canvas.grid.getOffset({x: pos.x, y: pos.y});
// line 150
const {x: px, y: py} = canvas.grid.getTopLeftPixels({i: gx, j: gy});
```

---

### ~~C2 — Note.create uses deprecated `text` field (Foundry v13)~~ FIXED 2026-05-18
**Files:** `foundry-module/src/hex-map.js:151-156`, `foundry-module/src/map-sync.js:70`
**Blocks:** hex pin placement, map sync push

In Foundry v13 `Note.create({ text: name })` must be `Note.create({ label: name })`. Pins are created without a visible label.

**Fix sketch:**
```js
// hex-map.js:155 and map-sync.js:70
await Note.create({ ..., label: name, ... });
```

---

### ~~C3 — Scene.create uses removed top-level lighting fields (Foundry v13)~~ FIXED 2026-05-18
**Files:** `foundry-module/src/scene-templates.js:10-45, 80-82`, `foundry-module/src/hex-map.js:51`
**Blocks:** All four SceneTemplates presets create scenes without any lighting/vision config

Removed top-level fields: `globalLight`, `darkness`, `tokenVision`
v13 replacements:
- `tokenVision` → `environment.tokenVision`
- `globalLight` → `environment.globalLight.enabled`
- `darkness` → `environment.darknessLevel`

**Fix sketch (per preset):**
```js
await Scene.create({
  ...,
  environment: {
    tokenVision: false,
    globalLight: { enabled: true },
    darknessLevel: 0.8,
  },
});
```
Also applies to `hex-map.js:51` (`tokenVision: false` → move into `environment`).

---

### ~~C4 — game.settings.get("campaignId") — setting never registered~~ FIXED 2026-05-18
**Files:** `foundry-module/src/scene-templates.js:91`, `foundry-module/src/main.js:23-61`
**Blocks:** Wilderness scenes never POST to /maps/ — throws uncaught exception

`scene-templates.js:91` calls `game.settings.get(MODULE_ID, "campaignId")` but `main.js` only registers `apiUrl`, `activeSystem`, and `autoCommitLore`. Foundry v13 throws on unregistered key reads.

**Fix:** Add to `main.js` `init` hook alongside the other `game.settings.register()` calls:
```js
game.settings.register(MODULE_ID, "campaignId", {
  name: "Active Campaign ID",
  hint: "UUID of the active Sanctum campaign for hex map tracking",
  scope: "world",
  config: true,
  type: String,
  default: "",
});
```

---

## WARNING — silently degraded

### ~~W1 — module.json compatibility declared as v12, not v13~~ FIXED 2026-05-18
**File:** `foundry-module/module.json:8`
`"verified": "12"` — update to `"13"` after v13 API fixes are applied. Currently shows a compatibility warning banner in Foundry.

---

### ~~W2 — map-sync.js reads `note.text` / `n.text` — wrong field in v13~~ FIXED 2026-05-18
**File:** `foundry-module/src/map-sync.js:17, 58`

- Line 17: `const name = note.text || note.label || ...` — `note.text` is always `undefined` in v13; relies on the `||` fallback to `note.label`
- Line 58: `canvas.scene.notes.contents.map((n) => n.text)` — produces a set of `undefined` values; deduplication check never fires; pull will attempt duplicate pins on every run

**Fix:**
```js
// line 17
const name = note.label || note.flags?.[MODULE_ID]?.location || "Unknown";
// line 58
new Set(canvas.scene.notes.contents.map((n) => n.label))
```

---

### ~~W3 — Hex exploration: backend complete, Foundry UI missing entirely~~ FIXED 2026-05-18
**No file** — feature gap
The `/maps` router (`backend/routers/maps.py`) has full CRUD for `HexCell.explored` including `mark_explored` and `bulk_explore` endpoints. No Foundry JS file calls any of these endpoints. The hex exploration feature is database-only with no user-facing way to mark hexes explored during play.

**Required:** A Foundry panel or hex-click handler that calls `PATCH /maps/{map_id}/cells/{col}/{row}` to toggle `explored`.

---

### ~~getSceneControlButtons: controls.find is not a function (Foundry v13)~~ FIXED 2026-05-18
**Files:** `dungeon-tracker.js`, `journey-tracker.js`, `map-sync.js`
v13 passes `controls` as an object keyed by name, not an array. Removed the broken hook from DungeonTracker and JourneyTracker (both have renderSceneDirectory buttons). Fixed MapSync with Array.isArray guard + object-key tools assignment.

---

### W4 — FactionTracker registered on renderCombatTracker — wrong sidebar
**File:** `foundry-module/src/faction-tracker.js:106`
FactionTracker button appears only inside the Combat Tracker sidebar when a combat encounter is active. Campaign-level faction management should be accessible from the Journal or Actors sidebar. This is a UX placement issue, not a crash.

---

### W5 — ai-panel.js uses raw jQuery DOM selector `#controls`
**File:** `foundry-module/src/ai-panel.js:100`
`$("#controls").append(btn)` — appends directly to the scene controls div. In v13 the controls DOM may have changed structure. Lower risk than other issues since the element still exists, but fragile. Consider using a proper Foundry hook (`getSceneControlButtons`) instead.

---

### ~~W6 — world-builder.js: empty campaign_id string causes 422 on tick tab~~ FIXED 2026-05-18
**File:** `foundry-module/src/world-builder.js:74`, `foundry-module/templates/world-builder.hbs`
If Campaign ID field is left blank, `POST /world/tick` receives `campaign_id: ""` and FastAPI returns 422 (UUID validation fails). The panel shows `result.error` but there is no inline validation or placeholder hint on the input. Add client-side guard or placeholder text.

---

## INFO — gaps and dead code

### I1 — module.json does not declare templateFiles
**File:** `foundry-module/module.json`
Templates loaded lazily per-panel on first render. Not a hard failure, but Foundry recommends pre-loading via `loadTemplates()`. Consider adding a `templateFiles` entry or calling `loadTemplates([...])` in the `init` hook.

---

### I2 — dungeon_procedures data missing encounter distance
**File:** `backend/data/ose_classes.json` (dungeon_procedures key)
Roadmap claims `[x] OSE system prompt expanded: THAC0, all five saves, turn procedure, light, surprise, encounter distance, reaction table`. Encounter distance values are hardcoded in `dungeon-tracker.hbs:85` only, not in the data file returned by `GET /rules/dungeon-procedures`. The endpoint response omits it.

---

### I3 — Docker compose cannot stand alone (no PG service)
**File:** `docker-compose.yml`
Only the `backend` service is defined. `DATABASE_URL` points to `192.168.1.8:5432` (tower.local). A fresh clone cannot `docker compose up` without the external PG host already running. Not a bug for the current single-machine setup, but worth noting for portability.

---

## Fix Priority Order

1. **C4** — Register `campaignId` setting in main.js (5 min, prevents throw on every scene template use)
2. **C2** — Fix `Note.create({label})` in hex-map.js and map-sync.js (10 min)
3. **W2** — Fix `note.label` / `n.label` reads in map-sync.js (5 min)
4. **C1** — Fix grid API calls in hex-map.js (15 min, unblocks Alt+click)
5. **C3** — Fix Scene.create lighting schema in scene-templates.js and hex-map.js (20 min)
6. **W1** — Update module.json verified to "13" (after all C-fixes applied)
7. **W3** — Implement hex exploration Foundry UI (large — new panel work)
8. **W4 / W5** — FactionTracker placement, ai-panel DOM selector (cosmetic, low priority)
9. **W6** — Campaign ID validation in WorldBuilder tick tab (small)
