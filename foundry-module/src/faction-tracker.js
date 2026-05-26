const { ApplicationV2, HandlebarsApplicationMixin } = foundry.applications.api;
const MODULE_ID = "sanctum";

export class FactionTracker extends HandlebarsApplicationMixin(ApplicationV2) {
  static DEFAULT_OPTIONS = {
    id: "sanctum-factions",
    window: { title: "Sanctum — Faction Tracker", resizable: true },
    position: { width: 560, height: 640 },
    classes: ["sanctum-factions"],
  };

  static PARTS = {
    main: { template: `modules/${MODULE_ID}/templates/faction-tracker.hbs` },
  };

  constructor(options = {}) {
    super(options);
    this._campaignId = options.campaignId ?? null;
  }

  async _prepareContext(options) {
    if (!this._campaignId) {
      const campaigns = await window.Sanctum.fetch("/campaigns");
      return { campaigns, factions: [], campaignId: null };
    }
    try {
      const factions = await window.Sanctum.fetch(`/factions/campaign/${this._campaignId}`);
      return { factions, campaignId: this._campaignId, campaigns: [] };
    } catch (e) {
      return { factions: [], campaignId: this._campaignId, campaigns: [], error: e.message };
    }
  }

  _onRender(context, options) {
    const $el = $(this.element);
    $el.find("#faction-campaign-select").on("change", (e) => {
      this._campaignId = e.target.value || null;
      this.render();
    });
    $el.find(".faction-add-btn").on("click", () => this._addFaction());
    $el.find(".faction-delete").on("click", (e) => this._deleteFaction(e.currentTarget.dataset.id));
    $el.find(".faction-hp-down").on("click", (e) => this._adjustHP(e.currentTarget.dataset.id, -1));
    $el.find(".faction-hp-up").on("click", (e) => this._adjustHP(e.currentTarget.dataset.id, 1));
    $el.find(".faction-log-turn").on("click", (e) => this._logTurn(e.currentTarget.dataset.id, e.currentTarget.dataset.name));
    $el.find(".faction-expand").on("click", (e) => {
      const id = e.currentTarget.dataset.id;
      $(this.element).find(`#faction-detail-${id}`).toggleClass("hidden");
    });
  }

  async _addFaction() {
    const name = await this._prompt("New faction name:");
    if (!name) return;
    await window.Sanctum.fetch("/factions/", {
      method: "POST",
      body: JSON.stringify({ campaign_id: this._campaignId, name }),
    });
    this.render();
  }

  async _deleteFaction(id) {
    if (!confirm("Delete this faction and all its assets?")) return;
    await window.Sanctum.fetch(`/factions/${id}`, { method: "DELETE" });
    this.render();
  }

  async _adjustHP(id, delta) {
    const factions = await window.Sanctum.fetch(`/factions/campaign/${this._campaignId}`);
    const f = factions.find(x => x.id === id);
    if (!f) return;
    const newHP = Math.max(0, Math.min(f.hp_max, f.hp_current + delta));
    await window.Sanctum.fetch(`/factions/${id}`, {
      method: "PATCH",
      body: JSON.stringify({ hp_current: newHP }),
    });
    this.render();
  }

  async _logTurn(id, name) {
    const desc = await this._prompt(`${name} — describe this faction turn action:`);
    if (!desc) return;
    await window.Sanctum.fetch(`/factions/${id}/turns`, {
      method: "POST",
      body: JSON.stringify({ description: desc }),
    });
    ui.notifications.info(`Sanctum | Faction turn logged for ${name}`);
  }

  _prompt(message) {
    return new Promise((resolve) => {
      new Dialog({
        title: "Sanctum",
        content: `<p>${message}</p><input id="sanctum-prompt-input" type="text" style="width:100%" />`,
        buttons: {
          ok: {
            label: "OK",
            callback: (html) => resolve(html.find("#sanctum-prompt-input").val().trim()),
          },
          cancel: { label: "Cancel", callback: () => resolve(null) },
        },
      }).render(true);
    });
  }

  static register() {
    Hooks.on("renderCombatTracker", (_app, html) => {
      const btn = $(`<button class="sanctum-faction-btn" title="Faction Tracker">⚑ Factions</button>`);
      btn.click(() => new FactionTracker().render(true));
      $(html).find(".combat-controls").append(btn);
    });
  }
}
