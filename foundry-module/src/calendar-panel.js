const MODULE_ID = "sanctum";

export class CalendarPanel extends Application {
  static get defaultOptions() {
    return foundry.utils.mergeObject(super.defaultOptions, {
      id: "sanctum-calendar",
      title: "Sanctum — Calendar & Time",
      template: `modules/${MODULE_ID}/templates/calendar-panel.hbs`,
      width: 420,
      height: 520,
      resizable: true,
      classes: ["sanctum-calendar"],
    });
  }

  constructor(options = {}) {
    super(options);
    this._campaignId = options.campaignId ?? null;
  }

  async getData() {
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

  activateListeners(html) {
    super.activateListeners(html);
    html.find("#cal-campaign-select").change((e) => {
      this._campaignId = e.target.value || null;
      this.render();
    });
    html.find("#cal-init-btn").click(() => this._initCalendar());
    html.find(".cal-advance-btn").click((e) => {
      const hours = parseFloat(e.currentTarget.dataset.hours || 0);
      const days = parseInt(e.currentTarget.dataset.days || 0);
      this._advance(hours, days);
    });
    html.find("#cal-custom-advance").click(() => this._customAdvance(html));
    html.find(".cal-reaction-btn").click(() => this._rollReaction(html));
    html.find(".cal-morale-btn").click(() => this._rollMorale(html));
    html.find("#cal-light-set").click(() => this._setLight(html));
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

  async _customAdvance(html) {
    const h = parseFloat(html.find("#cal-advance-hours").val()) || 0;
    const d = parseInt(html.find("#cal-advance-days").val()) || 0;
    if (!h && !d) return;
    await this._advance(h, d);
  }

  async _rollReaction(html) {
    const result = await window.Sanctum.fetch("/rules/reaction", {
      method: "POST",
      body: JSON.stringify({ system: window.Sanctum.system, ai_flavor: false }),
    });
    html.find("#cal-roll-result").html(
      `<strong>Reaction:</strong> ${result.result} (${result.total}) — ${result.description}`
    );
  }

  async _rollMorale(html) {
    const result = await window.Sanctum.fetch("/rules/morale", {
      method: "POST",
      body: JSON.stringify({ system: window.Sanctum.system, ai_flavor: false }),
    });
    html.find("#cal-roll-result").html(
      `<strong>Morale:</strong> ${result.result} (${result.total}) — ${result.description}`
    );
  }

  async _setLight(html) {
    const hours = parseFloat(html.find("#cal-light-input").val()) || 0;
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
