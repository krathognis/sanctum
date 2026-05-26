const { ApplicationV2, HandlebarsApplicationMixin } = foundry.applications.api;
const MODULE_ID = "sanctum";

export class XPPanel extends HandlebarsApplicationMixin(ApplicationV2) {
  static DEFAULT_OPTIONS = {
    id: "sanctum-xp",
    window: { title: "Sanctum — XP & Leveling", resizable: true },
    position: { width: 480, height: 560 },
    classes: ["sanctum-xp"],
  };

  static PARTS = {
    main: { template: `modules/${MODULE_ID}/templates/xp-panel.hbs` },
  };

  constructor(options = {}) {
    super(options);
    this._campaignId = options.campaignId ?? null;
  }

  async _prepareContext(options) {
    if (!this._campaignId) {
      const campaigns = await window.Sanctum.fetch("/campaigns");
      return { campaigns, characters: [], campaignId: null };
    }
    try {
      const characters = await window.Sanctum.fetch(`/characters/campaign/${this._campaignId}?include_retainers=false`);
      const system = window.Sanctum.system;
      const withXP = await Promise.all(characters.map(async (c) => {
        try {
          const table = await window.Sanctum.fetch(`/rules/xp-table?system=${system}&character_class=${encodeURIComponent(c.character_class || "default")}`);
          return { ...c, thresholds: table.thresholds };
        } catch (_) {
          return { ...c, thresholds: [] };
        }
      }));
      return { characters: withXP, campaignId: this._campaignId, campaigns: [], system };
    } catch (e) {
      return { characters: [], campaignId: this._campaignId, campaigns: [], error: e.message };
    }
  }

  _onRender(context, options) {
    const $el = $(this.element);
    $el.find("#xp-campaign-select").on("change", (e) => {
      this._campaignId = e.target.value || null;
      this.render();
    });
    $el.find(".xp-award-all-btn").on("click", () => this._awardAll());
    $el.find(".xp-award-btn").on("click", (e) => {
      this._awardOne(e.currentTarget.dataset.id, e.currentTarget.dataset.name);
    });
  }

  async _awardAll() {
    const amountStr = await this._prompt("XP to award to entire party:");
    if (!amountStr) return;
    const amount = parseInt(amountStr);
    if (!amount || isNaN(amount)) return;

    const chars = await window.Sanctum.fetch(`/characters/campaign/${this._campaignId}?include_retainers=false`);
    const results = await Promise.all(chars.map(c =>
      window.Sanctum.fetch(`/characters/${c.id}/award-xp`, {
        method: "POST",
        body: JSON.stringify({ amount, system: window.Sanctum.system, reason: "Party award" }),
      })
    ));

    const levelUps = results.filter(r => r.leveled_up).map(r => r.name);
    if (levelUps.length) {
      ui.notifications.info(`Sanctum | LEVEL UP! ${levelUps.join(", ")} reached a new level!`);
    } else {
      ui.notifications.info(`Sanctum | Awarded ${amount} XP to ${results.length} characters.`);
    }
    this.render();
  }

  async _awardOne(id, name) {
    const amountStr = await this._prompt(`XP to award to ${name}:`);
    if (!amountStr) return;
    const amount = parseInt(amountStr);
    if (!amount || isNaN(amount)) return;

    const result = await window.Sanctum.fetch(`/characters/${id}/award-xp`, {
      method: "POST",
      body: JSON.stringify({ amount, system: window.Sanctum.system }),
    });

    if (result.leveled_up) {
      ui.notifications.info(`Sanctum | LEVEL UP! ${name} reached level ${result.level}!`);
    } else {
      ui.notifications.info(`Sanctum | Awarded ${amount} XP to ${name}. (${result.xp_total} / ${result.xp_next})`);
    }
    this.render();
  }

  _prompt(message) {
    return new Promise((resolve) => {
      new Dialog({
        title: "Sanctum",
        content: `<p>${message}</p><input id="sanctum-prompt-input" type="number" min="0" style="width:100%" />`,
        buttons: {
          ok: { label: "Award", callback: (html) => resolve(html.find("#sanctum-prompt-input").val()) },
          cancel: { label: "Cancel", callback: () => resolve(null) },
        },
      }).render(true);
    });
  }

  static register() {
    const addBtn = (html) => {
      const $h = $(html);
      if ($h.find(".sanctum-xp-btn").length) return;
      const btn = $(`<button class="sanctum-xp-btn" title="XP & Leveling">★ XP</button>`);
      btn.click(() => new XPPanel().render(true));
      $h.find(".header-actions").append(btn);
    };
    Hooks.on("renderActorDirectory", (_app, html) => addBtn(html));
  }
}
