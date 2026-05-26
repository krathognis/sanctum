const { ApplicationV2, HandlebarsApplicationMixin } = foundry.applications.api;
const MODULE_ID = "sanctum";

export class CalendarPanel extends HandlebarsApplicationMixin(ApplicationV2) {
  static DEFAULT_OPTIONS = {
    id: "sanctum-calendar",
    window: { title: "Sanctum — Calendar & Time", resizable: true },
    position: { width: 420, height: 520 },
    classes: ["sanctum-calendar"],
  };

  static PARTS = {
    main: { template: `modules/${MODULE_ID}/templates/calendar-panel.hbs` },
  };

  constructor(options = {}) {
    super(options);
    this._campaignId = options.campaignId ?? null;
  }

  async _prepareContext(options) {
    if (!this._campaignId) {
      const campaigns = await window.Sanctum.fetch("/campaigns");
      return { campaigns, calendar: null, campaignId: null };
    }
    try {
      const calendar = await window.Sanctum.fetch(`/calendar/${this._campaignId}`);
      return { calendar, campaignId: this._campaignId, campaigns: [] };
    } catch (e) {
      if (e.message.includes("404")) {
        return { calendar: null, campaignId: this._campaignId, campaigns: [], needsInit: true };
      }
      return { calendar: null, campaignId: this._campaignId, campaigns: [], error: e.message };
    }
  }

  _onRender(context, options) {
    const $el = $(this.element);
    $el.find("#cal-campaign-select").on("change", (e) => {
      this._campaignId = e.target.value || null;
      this.render();
    });
    $el.find("#cal-init-btn").on("click", () => this._initCalendar());
    $el.find(".cal-advance-btn").on("click", (e) => {
      const hours = parseFloat(e.currentTarget.dataset.hours || 0);
      const days = parseInt(e.currentTarget.dataset.days || 0);
      this._advance(hours, days);
    });
    $el.find("#cal-custom-advance").on("click", () => this._customAdvance());
    $el.find(".cal-reaction-btn").on("click", () => this._rollReaction());
    $el.find(".cal-morale-btn").on("click", () => this._rollMorale());
    $el.find("#cal-light-set").on("click", () => this._setLight());
  }

  async _initCalendar() {
    await window.Sanctum.fetch("/calendar/", {
      method: "POST",
      body: JSON.stringify({ campaign_id: this._campaignId }),
    });
    this.render();
  }

  async _advance(hours, days) {
    await window.Sanctum.fetch(`/calendar/${this._campaignId}/advance`, {
      method: "POST",
      body: JSON.stringify({ hours, days }),
    });
    this.render();
  }

  async _customAdvance() {
    const $el = $(this.element);
    const h = parseFloat($el.find("#cal-advance-hours").val()) || 0;
    const d = parseInt($el.find("#cal-advance-days").val()) || 0;
    if (!h && !d) return;
    await this._advance(h, d);
  }

  async _rollReaction() {
    const result = await window.Sanctum.fetch("/rules/reaction", {
      method: "POST",
      body: JSON.stringify({ system: window.Sanctum.system, ai_flavor: false }),
    });
    $(this.element).find("#cal-roll-result").html(
      `<strong>Reaction:</strong> ${result.result} (${result.total}) — ${result.description}`
    );
  }

  async _rollMorale() {
    const result = await window.Sanctum.fetch("/rules/morale", {
      method: "POST",
      body: JSON.stringify({ system: window.Sanctum.system, ai_flavor: false }),
    });
    $(this.element).find("#cal-roll-result").html(
      `<strong>Morale:</strong> ${result.result} (${result.total}) — ${result.description}`
    );
  }

  async _setLight() {
    const hours = parseFloat($(this.element).find("#cal-light-input").val()) || 0;
    await window.Sanctum.fetch(`/calendar/${this._campaignId}/light?hours=${hours}`, { method: "POST" });
    this.render();
  }

  static register() {
    Hooks.on("renderSceneDirectory", (_app, html) => {
      const btn = $(`<button class="sanctum-cal-btn" title="Calendar & Time">⌚ Time</button>`);
      btn.click(() => new CalendarPanel().render(true));
      $(html).find(".header-actions").prepend(btn);
    });
  }
}
