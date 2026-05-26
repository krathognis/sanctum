const { ApplicationV2, HandlebarsApplicationMixin } = foundry.applications.api;
const MODULE_ID = "sanctum";

const WATCHES = ["Dawn", "Morning", "Afternoon", "Dusk"];

const SEASONS = {
  winter: "Winter",
  spring: "Spring",
  summer: "Summer",
  autumn: "Autumn",
  hitching: "Hitching (Unseason)",
  vague: "Vague (Unseason)",
};

const TERRAIN = {
  road:       { label: "Road",            lostChance: 0 },
  track:      { label: "Track / trail",   lostChance: 1 },
  plains:     { label: "Plains / fields", lostChance: 1 },
  forest:     { label: "Forest",          lostChance: 2 },
  hills:      { label: "Hills",           lostChance: 2 },
  mountains:  { label: "Mountains",       lostChance: 3 },
  swamp:      { label: "Swamp / bog",     lostChance: 3 },
};

const JOURNEY_EVENTS = [
  null,
  "Encounter — roll on wandering monster table for terrain.",
  "Setback — path blocked, wrong turn, or terrain obstacle delays the party.",
  "Uneventful travel.",
  "Uneventful travel.",
  "Discovery — notable landmark, abandoned structure, or shortcut spotted.",
  "Windfall — cache, friendly traveller, or exceptionally clear trail ahead.",
];

export class JourneyTracker extends HandlebarsApplicationMixin(ApplicationV2) {
  static DEFAULT_OPTIONS = {
    id: "sanctum-journey",
    window: { title: "Sanctum — Journey Tracker" },
    position: { width: 380, height: 520 },
    classes: ["sanctum-journey"],
  };

  static PARTS = {
    main: { template: `modules/${MODULE_ID}/templates/journey-tracker.hbs` },
  };

  constructor(options = {}) {
    super(options);
    this._trackerState = this._loadState();
  }

  _loadState() {
    const raw = game.settings.get(MODULE_ID, "journeyTrackerState");
    if (raw) {
      try { return JSON.parse(raw); } catch (_) {}
    }
    return {
      day: 1,
      watch: 1,
      season: "summer",
      terrain: "forest",
      hexesToday: 0,
      weather: null,
      log: [],
    };
  }

  _saveState() {
    game.settings.set(MODULE_ID, "journeyTrackerState", JSON.stringify(this._trackerState));
  }

  async _prepareContext(options) {
    const s = this._trackerState;
    const w = s.weather;
    return {
      ...s,
      watchLabel: WATCHES[s.watch - 1] || "Dawn",
      isNewDay: s.watch === 1,
      seasons: Object.entries(SEASONS).map(([k, v]) => ({ key: k, label: v, selected: k === s.season })),
      terrains: Object.entries(TERRAIN).map(([k, v]) => ({ key: k, label: v.label, selected: k === s.terrain })),
      weatherDesc: w ? w.description : "—",
      weatherEffects: w ? w.effects : [],
      weatherImpeded: w?.travel_impeded ?? false,
      weatherVisibility: w?.poor_visibility ?? false,
      weatherWet: w?.wet_conditions ?? false,
      weatherFlavor: w?.flavor ?? "",
    };
  }

  _onRender(context, options) {
    const $el = $(this.element);
    $el.find("#jt-advance").on("click", () => this._advanceWatch());
    $el.find("#jt-weather").on("click", () => this._rollWeather());
    $el.find("#jt-journey-check").on("click", () => this._journeyCheck());
    $el.find("#jt-lost-check").on("click", () => this._lostCheck());
    $el.find("#jt-reset").on("click", () => this._reset());
    $el.find("#jt-season").on("change", (e) => { this._trackerState.season = e.target.value; this._saveState(); this.render(); });
    $el.find("#jt-terrain").on("change", (e) => { this._trackerState.terrain = e.target.value; this._saveState(); this.render(); });
  }

  async _advanceWatch() {
    const s = this._trackerState;
    s.watch++;
    if (s.watch > 4) {
      s.watch = 1;
      s.day++;
      s.hexesToday = 0;
      s.weather = null;
      this._log(`── Day ${s.day} begins. ──`);
    }
    const label = WATCHES[s.watch - 1];
    this._log(`Watch ${s.watch} (${label}): party moves out.`);
    if (s.watch === 1 && !s.weather) {
      await this._rollWeather(true);
    }
    this._saveState();
    this.render();
  }

  async _rollWeather(silent = false) {
    const s = this._trackerState;
    try {
      const result = await window.Sanctum.fetch("/rules/weather", {
        method: "POST",
        body: JSON.stringify({ season: s.season, ai_flavor: false, system: window.Sanctum.system }),
      });
      s.weather = result;
      const effectStr = result.effects.length ? ` [${result.effects.join(",")}]` : "";
      this._log(`Weather (${s.season}): ${result.description}${effectStr}`);
      if (result.travel_impeded) this._log("  ⚠ Travel impeded today.");
      if (result.poor_visibility) this._log("  ⚠ Poor visibility.");
    } catch (err) {
      this._log(`Weather roll failed: ${err.message}`);
    }
    if (!silent) { this._saveState(); this.render(); }
  }

  _journeyCheck() {
    const roll = Math.ceil(Math.random() * 6);
    const outcome = JOURNEY_EVENTS[roll];
    this._log(`Journey check: ${roll}/6 — ${outcome}`);
    if (roll === 1) ui.notifications.warn(`Sanctum | Encounter! Day ${this._trackerState.day}, Watch ${this._trackerState.watch}`);
    this._saveState();
    this.render();
  }

  _lostCheck() {
    const s = this._trackerState;
    const terrain = TERRAIN[s.terrain] || TERRAIN.forest;
    let chance = terrain.lostChance;
    if (s.weather?.poor_visibility) chance = Math.min(6, chance + 1);
    if (chance === 0) {
      this._log("Getting lost: road — no chance.");
      this._saveState(); this.render(); return;
    }
    const roll = Math.ceil(Math.random() * 6);
    const lost = roll <= chance;
    this._log(`Getting lost: ${roll}/6 vs ${chance}-in-6 (${terrain.label}${s.weather?.poor_visibility ? " + fog" : ""}) — ${lost ? "LOST!" : "on course."}`);
    if (lost) ui.notifications.warn(`Sanctum | Party is lost! Day ${s.day}, Watch ${s.watch}`);
    this._saveState();
    this.render();
  }

  _reset() {
    if (!confirm("Reset journey tracker to day 1?")) return;
    this._trackerState = { day: 1, watch: 1, season: "summer", terrain: "forest", hexesToday: 0, weather: null, log: [] };
    this._saveState();
    this.render();
  }

  _log(msg) {
    this._trackerState.log.unshift(msg);
    this._trackerState.log = this._trackerState.log.slice(0, 40);
  }

  static registerSettings() {
    game.settings.register(MODULE_ID, "journeyTrackerState", {
      name: "Journey Tracker State",
      scope: "world",
      config: false,
      type: String,
      default: "",
    });
  }

  static register() {
    JourneyTracker.registerSettings();
    Hooks.on("getSceneControlButtons", (controls) => {
      const group = Array.isArray(controls) ? controls.find(c => c.name === "tokens") : controls["tokens"];
      if (!group) return;
      const tool = { name: "sanctum-journey", title: "Sanctum: Journey Tracker", icon: "fas fa-route", button: true, onClick: () => new JourneyTracker().render(true) };
      if (Array.isArray(group.tools)) group.tools.push(tool);
      else group.tools["sanctum-journey"] = tool;
    });
    Hooks.on("renderSceneDirectory", (_app, html) => {
      const btn = $(`<button class="sanctum-journey-btn" title="Journey Tracker">⊞ Journey</button>`);
      btn.click(() => new JourneyTracker().render(true));
      $(html).find(".header-actions").append(btn);
    });
  }
}
