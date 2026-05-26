import { SanctumPanel } from "./ai-panel.js";
import { LoreBrowser } from "./lore-browser.js";
import { SceneExpander } from "./scene-expand.js";
import { HexMapCreator } from "./hex-map.js";
import { HandoutManager } from "./handout-manager.js";
import { MapSync } from "./map-sync.js";
import { SceneTemplates } from "./scene-templates.js";
import { DialogPanel } from "./dialog-panel.js";
import { ReviewQueue } from "./review-queue.js";
import { FactionTracker } from "./faction-tracker.js";
import { ThreadTracker } from "./thread-tracker.js";
import { NPCGraph } from "./npc-graph.js";
import { XPPanel } from "./xp-panel.js";
import { CalendarPanel } from "./calendar-panel.js";
import { MythicOracle } from "./mythic-oracle.js";
import { DungeonTracker } from "./dungeon-tracker.js";
import { JourneyTracker } from "./journey-tracker.js";
import { WorldBuilder } from "./world-builder.js";
import { DungeonManager } from "./dungeon-manager.js";

const MODULE_ID = "sanctum";
const DEFAULT_API = "http://localhost:8000";

Hooks.once("init", () => {
  game.settings.register(MODULE_ID, "apiUrl", {
    name: "Sanctum API URL",
    hint: "URL of the Sanctum FastAPI backend running on tower.local",
    scope: "world",
    config: true,
    type: String,
    default: DEFAULT_API,
  });

  game.settings.register(MODULE_ID, "activeSystem", {
    name: "Active RPG System",
    hint: "Rule system the AI uses for tone and mechanics context",
    scope: "world",
    config: true,
    type: String,
    choices: {
      ose:          "Old-School Essentials",
      ose_advanced: "OSE Advanced Fantasy (Carcass Crawler)",
      dcc:          "Dungeon Crawl Classics",
      swn:          "Stars/Worlds Without Number",
      fgg:          "For Gold & Glory",
      ars:          "Advanced Roleplay System",
      osric:        "OSRIC 3.0 (placeholder)",
    },
    default: "ose",
  });

  game.settings.register(MODULE_ID, "autoCommitLore", {
    name: "Auto-commit AI lore",
    hint: "Write AI-generated lore directly to vault without review step",
    scope: "world",
    config: true,
    type: Boolean,
    default: false,
  });

  game.settings.register(MODULE_ID, "campaignId", {
    name: "Active Campaign ID",
    hint: "UUID of the active Sanctum campaign for hex map and wilderness scene tracking",
    scope: "world",
    config: true,
    type: String,
    default: "",
  });

  console.log(`${MODULE_ID} | Settings registered`);
});

Hooks.once("ready", () => {
  SanctumPanel.register();
  LoreBrowser.register();
  SceneExpander.register();
  HexMapCreator.register();
  HandoutManager.register();
  MapSync.register();
  SceneTemplates.register();
  DialogPanel.register();
  ReviewQueue.register();
  FactionTracker.register();
  ThreadTracker.register();
  NPCGraph.register();
  XPPanel.register();
  CalendarPanel.register();
  MythicOracle.register();
  DungeonTracker.register();
  JourneyTracker.register();
  WorldBuilder.register();
  DungeonManager.register();

  // Some sidebar tabs render before ready fires; re-render so hooks are registered.
  setTimeout(() => {
    if (ui.journal?.rendered) ui.journal.render(true);
    if (ui.scenes?.rendered) ui.scenes.render(true);
  }, 0);

  console.log(`${MODULE_ID} | Ready`);
});

// Global API helper — usable from macros and other modules
window.Sanctum = {
  get apiUrl() {
    return game.settings.get(MODULE_ID, "apiUrl");
  },
  get system() {
    return game.settings.get(MODULE_ID, "activeSystem");
  },
  async fetch(path, options = {}) {
    const url = `${this.apiUrl}${path}`;
    const res = await fetch(url, {
      headers: { "Content-Type": "application/json" },
      ...options,
    });
    if (!res.ok) throw new Error(`Sanctum API ${res.status}: ${await res.text()}`);
    return res.json();
  },
  async expandScene(description, context = {}) {
    return this.fetch("/ai/expand/scene", {
      method: "POST",
      body: JSON.stringify({ description, context, system: this.system }),
    });
  },
  async expandNPC(npcName, role = "commoner", context = {}) {
    return this.fetch("/ai/expand/npc", {
      method: "POST",
      body: JSON.stringify({ npc_name: npcName, role, context, system: this.system }),
    });
  },
  async expandLocation(locationName, terrain = "dungeon", context = {}) {
    return this.fetch("/ai/expand/location", {
      method: "POST",
      body: JSON.stringify({ location_name: locationName, terrain, context, system: this.system }),
    });
  },
  async roll(notation, reason = "") {
    return this.fetch("/rules/roll", {
      method: "POST",
      body: JSON.stringify({ notation, reason, system: this.system }),
    });
  },
  async generateHandout(type, name, context = "") {
    return this.fetch("/ai/handout", {
      method: "POST",
      body: JSON.stringify({ type, name, context, system: this.system }),
    });
  },
};
