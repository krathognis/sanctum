const MODULE_ID = "sanctum";

const LIGHT_SOURCES = {
  torch:   { turns: 6,  label: "Torch (6 turns, 30')" },
  lantern: { turns: 24, label: "Lantern (24 turns, 30')" },
  candle:  { turns: 12, label: "Candle (12 turns, 5')" },
  spell:   { turns: null, label: "Magical light (permanent)" },
  none:    { turns: 0,  label: "No light" },
};

export class DungeonTracker extends Application {
  static get defaultOptions() {
    return foundry.utils.mergeObject(super.defaultOptions, {
      id: "sanctum-dungeon",
      title: "Sanctum — Dungeon Tracker",
      template: `modules/${MODULE_ID}/templates/dungeon-tracker.hbs`,
      width: 360,
      height: 480,
      resizable: false,
      classes: ["sanctum-dungeon"],
    });
  }

  constructor(options = {}) {
    super(options);
    // Persistent state stored in world settings
    this._state = this._loadState();
  }

  _loadState() {
    const raw = game.settings.get(MODULE_ID, "dungeonTrackerState");
    if (raw) {
      try { return JSON.parse(raw); } catch (_) {}
    }
    return {
      turn: 1,
      turnsSinceWander: 0,
      turnsSinceRest: 0,
      lightSource: "torch",
      lightRemaining: 6,
      noise: 0,
      failureClockEnabled: false,
      failureClockMax: 10,
      failureClockCurrent: 10,
      encounterDie: "d6",
      log: [],
    };
  }

  _saveState() {
    game.settings.set(MODULE_ID, "dungeonTrackerState", JSON.stringify(this._state));
  }

  getData() {
    const s = this._state;
    const src = LIGHT_SOURCES[s.lightSource] || LIGHT_SOURCES.none;
    const lightPct = src.turns ? Math.max(0, (s.lightRemaining / src.turns) * 100) : 100;
    const wanderDue = s.turnsSinceWander >= 2;
    const restDue = s.turnsSinceRest >= 5;
    const clockPct = s.failureClockEnabled
      ? Math.max(0, (s.failureClockCurrent / s.failureClockMax) * 100)
      : 100;
    return {
      ...s,
      lightSourceLabel: src.label,
      lightPct,
      lightWarning: s.lightRemaining <= 2 && src.turns !== null,
      lightOut: s.lightRemaining <= 0 && src.turns !== null,
      wanderDue,
      restDue,
      clockPct,
      clockExpired: s.failureClockEnabled && s.failureClockCurrent <= 0,
      lightSources: Object.entries(LIGHT_SOURCES).map(([k, v]) => ({
        key: k, label: v.label, selected: k === s.lightSource,
      })),
    };
  }

  activateListeners(html) {
    super.activateListeners(html);
    html.find("#dt-advance").click(() => this._advanceTurn(html));
    html.find("#dt-wander").click(() => this._wanderCheck(html));
    html.find("#dt-rest").click(() => this._takeRest(html));
    html.find("#dt-light-source").change((e) => this._setLightSource(e.target.value));
    html.find("#dt-light-refill").click(() => this._refillLight());
    html.find("#dt-reset").click(() => this._reset());
    html.find("#dt-clock-toggle").click(() => this._toggleClock());
    html.find("#dt-clock-tick").click(() => this._tickClock());
    html.find("#dt-clock-max").change((e) => this._setClockMax(parseInt(e.target.value)));
    html.find("#dt-encounter-die").change((e) => { this._state.encounterDie = e.target.value; this._saveState(); });
  }

  _advanceTurn(html) {
    const s = this._state;
    s.turn++;
    s.turnsSinceWander++;
    s.turnsSinceRest++;

    // Drain light
    const src = LIGHT_SOURCES[s.lightSource];
    if (src && src.turns !== null && s.lightRemaining > 0) {
      s.lightRemaining = Math.max(0, s.lightRemaining - 1);
    }

    let msg = `Turn ${s.turn}: 10 minutes pass.`;

    if (s.lightRemaining === 2) msg += " ⚠ Light nearly out!";
    if (s.lightRemaining === 0 && src?.turns !== null) msg += " 🕯 LIGHT OUT — the dungeon goes dark.";
    if (s.turnsSinceWander >= 2) msg += " — Wandering monster check due!";
    if (s.turnsSinceRest >= 5) msg += " — Rest required!";

    this._log(msg);
    this._saveState();
    this.render();
  }

  _wanderCheck(html) {
    const s = this._state;
    const sides = s.encounterDie === "d8" ? 8 : 6;
    const roll = Math.ceil(Math.random() * sides);
    const encounter = roll === 1;
    s.turnsSinceWander = 0;

    const msg = encounter
      ? `⚔ Wandering check: ${roll}/${sides} — ENCOUNTER! Roll on wandering table.`
      : `✓ Wandering check: ${roll}/${sides} — No encounter.`;

    this._log(msg);
    if (encounter) {
      ui.notifications.warn(`Sanctum | Wandering Monster! Turn ${s.turn}`);
    }
    this._saveState();
    this.render();
  }

  _toggleClock() {
    const s = this._state;
    s.failureClockEnabled = !s.failureClockEnabled;
    if (s.failureClockEnabled) {
      s.failureClockCurrent = s.failureClockMax;
      this._log(`Failure Clock started (${s.failureClockMax} beats).`);
    } else {
      this._log("Failure Clock disabled.");
    }
    this._saveState();
    this.render();
  }

  _tickClock() {
    const s = this._state;
    if (!s.failureClockEnabled) return;
    s.failureClockCurrent = Math.max(0, s.failureClockCurrent - 1);
    if (s.failureClockCurrent === 0) {
      this._log("⚠ FAILURE CLOCK EXPIRED — the scenario consequence triggers!");
      ui.notifications.error(`Sanctum | Failure Clock: ZERO — consequence triggers!`);
    } else {
      this._log(`Failure Clock ticked: ${s.failureClockCurrent}/${s.failureClockMax} remaining.`);
    }
    this._saveState();
    this.render();
  }

  _setClockMax(val) {
    if (!val || val < 1) return;
    this._state.failureClockMax = val;
    this._state.failureClockCurrent = val;
    this._saveState();
    this.render();
  }

  _takeRest(html) {
    const s = this._state;
    s.turn++;
    s.turnsSinceRest = 0;
    // Light still drains during rest
    const src = LIGHT_SOURCES[s.lightSource];
    if (src && src.turns !== null && s.lightRemaining > 0) {
      s.lightRemaining = Math.max(0, s.lightRemaining - 1);
    }
    this._log(`Turn ${s.turn}: Party rests (1 turn). Wandering check during rest.`);
    this._wanderCheck(html);
  }

  _setLightSource(key) {
    const src = LIGHT_SOURCES[key];
    if (!src) return;
    this._state.lightSource = key;
    this._state.lightRemaining = src.turns ?? 999;
    this._log(`Light source changed to: ${src.label}`);
    this._saveState();
    this.render();
  }

  _refillLight() {
    const src = LIGHT_SOURCES[this._state.lightSource];
    if (!src || src.turns === null) return;
    this._state.lightRemaining = src.turns;
    this._log(`${src.label.split("(")[0].trim()} replaced/refilled.`);
    this._saveState();
    this.render();
  }

  _reset() {
    if (!confirm("Reset dungeon tracker to turn 1?")) return;
    this._state = {
      turn: 1, turnsSinceWander: 0, turnsSinceRest: 0,
      lightSource: "torch", lightRemaining: 6, noise: 0,
      failureClockEnabled: false, failureClockMax: 10, failureClockCurrent: 10,
      encounterDie: "d6", log: [],
    };
    this._saveState();
    this.render();
  }

  _log(msg) {
    this._state.log.unshift(msg);
    this._state.log = this._state.log.slice(0, 30);
  }

  static registerSettings() {
    game.settings.register(MODULE_ID, "dungeonTrackerState", {
      name: "Dungeon Tracker State",
      scope: "world",
      config: false,
      type: String,
      default: "",
    });
  }

  static register() {
    DungeonTracker.registerSettings();
    // Add button to Scene Controls toolbar
    Hooks.on("getSceneControlButtons", (controls) => {
      const tokenControl = controls.find(c => c.name === "token");
      if (tokenControl) {
        tokenControl.tools.push({
          name: "sanctum-dungeon",
          title: "Sanctum: Dungeon Tracker",
          icon: "fas fa-dungeon",
          onClick: () => new DungeonTracker().render(true),
          button: true,
        });
      }
    });
    // Also hook into the scene directory header
    Hooks.on("renderSceneDirectory", (_app, html) => {
      const btn = $(`<button class="sanctum-dungeon-btn" title="Dungeon Tracker">⊞ Dungeon</button>`);
      btn.click(() => new DungeonTracker().render(true));
      $(html).find(".header-actions").append(btn);
    });
  }
}
