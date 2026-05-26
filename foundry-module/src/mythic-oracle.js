const { ApplicationV2, HandlebarsApplicationMixin } = foundry.applications.api;
const MODULE_ID = "sanctum";

const ODDS_LABELS = {
  impossible:      "Impossible",
  no_way:          "No Way",
  very_unlikely:   "Very Unlikely",
  unlikely:        "Unlikely",
  fifty_fifty:     "50/50",
  somewhat_likely: "Somewhat Likely",
  likely:          "Likely",
  very_likely:     "Very Likely",
  near_certain:    "Near Certain",
  has_to_be:       "Has to Be",
};

const ANSWER_CLASS = {
  "Exceptional Yes": "oracle-yes-ex",
  "Yes":             "oracle-yes",
  "No":              "oracle-no",
  "Exceptional No":  "oracle-no-ex",
};

const SCENE_CLASS = {
  as_expected: "oracle-yes",
  altered:     "oracle-no",
  interrupted: "oracle-no-ex",
};

export class MythicOracle extends HandlebarsApplicationMixin(ApplicationV2) {
  static DEFAULT_OPTIONS = {
    id: "sanctum-oracle",
    window: { title: "Sanctum — Mythic Oracle", resizable: true },
    position: { width: 480, height: 660 },
    classes: ["sanctum-oracle"],
  };

  static PARTS = {
    main: { template: `modules/${MODULE_ID}/templates/mythic-oracle.hbs` },
  };

  constructor(options = {}) {
    super(options);
    this._campaignId = options.campaignId ?? null;
    this._oracleState = null;
    this._log = [];
  }

  async _prepareContext(options) {
    if (!this._campaignId) {
      const campaigns = await window.Sanctum.fetch("/campaigns");
      return { campaigns, state: null, log: [], campaignId: null, oddsOptions: ODDS_LABELS };
    }
    try {
      this._oracleState = await window.Sanctum.fetch(`/oracle/${this._campaignId}`);
      const logData = await window.Sanctum.fetch(`/oracle/${this._campaignId}/log`);
      this._log = logData.log.slice(0, 20);
    } catch (e) {
      if (e.message.includes("404")) {
        return { state: null, log: [], campaignId: this._campaignId, campaigns: [], needsInit: true, oddsOptions: ODDS_LABELS };
      }
    }
    return {
      state: this._oracleState,
      log: this._log,
      campaignId: this._campaignId,
      campaigns: [],
      oddsOptions: ODDS_LABELS,
      needsInit: false,
    };
  }

  _onRender(context, options) {
    const $el = $(this.element);
    $el.find("#oracle-campaign-select").on("change", (e) => {
      this._campaignId = e.target.value || null;
      this.render();
    });
    $el.find("#oracle-init-btn").on("click", () => this._initOracle());
    $el.find("#oracle-fate-btn").on("click", () => this._fateCheck());
    $el.find("#oracle-scene-btn").on("click", () => this._sceneCheck());
    $el.find("#oracle-event-btn").on("click", () => this._randomEvent());
    $el.find("#oracle-chaos-up").on("click", () => this._adjustChaos(1));
    $el.find("#oracle-chaos-down").on("click", () => this._adjustChaos(-1));
    $el.find("#oracle-clear-log").on("click", () => this._clearLog());
    $el.find("#oracle-degrees-btn").on("click", () => this._degreesCheck());
    $el.find("#oracle-detail-btn").on("click", () => this._detailCheck());
  }

  async _initOracle() {
    await window.Sanctum.fetch("/oracle/", {
      method: "POST",
      body: JSON.stringify({ campaign_id: this._campaignId }),
    });
    this.render();
  }

  async _fateCheck() {
    const $el = $(this.element);
    const odds = $el.find("#oracle-odds-select").val();
    const question = $el.find("#oracle-question").val().trim();

    const result = await window.Sanctum.fetch(`/oracle/${this._campaignId}/fate-check`, {
      method: "POST",
      body: JSON.stringify({ odds, question }),
    });

    const cls = ANSWER_CLASS[result.answer] || "oracle-yes";
    this._appendResult(`
      <div class="oracle-result ${cls}">
        ${question ? `<em>${question}</em><br>` : ""}
        <strong>${result.answer}</strong>
        <span class="oracle-meta">Roll ${result.roll} vs ${result.threshold} (${ODDS_LABELS[odds]}, CF ${result.chaos_factor})</span>
        ${result.random_event_triggered ? '<span class="oracle-event-flag">⚡ Random Event triggered!</span>' : ""}
      </div>
    `);

    if (result.random_event_triggered) {
      await this._randomEvent();
    }

    $el.find("#oracle-question").val("");
    this._oracleState = await window.Sanctum.fetch(`/oracle/${this._campaignId}`);
    $(this.element).find(".oracle-cf-value").text(this._oracleState.chaos_factor);
  }

  async _sceneCheck() {
    const result = await window.Sanctum.fetch(`/oracle/${this._campaignId}/scene-check`, {
      method: "POST",
      body: JSON.stringify({}),
    });

    const cls = SCENE_CLASS[result.outcome] || "oracle-yes";
    this._appendResult(`
      <div class="oracle-result ${cls}">
        <strong>Scene ${result.scene_number}: ${result.outcome.replace("_", " ").toUpperCase()}</strong>
        <span class="oracle-meta">${result.description} (Roll ${result.roll} vs CF ${result.chaos_factor})</span>
      </div>
    `);

    this._oracleState = await window.Sanctum.fetch(`/oracle/${this._campaignId}`);
    const $el = $(this.element);
    $el.find(".oracle-cf-value").text(this._oracleState.chaos_factor);
    $el.find(".oracle-scene-value").text(this._oracleState.scene_number);
  }

  async _randomEvent() {
    const result = await window.Sanctum.fetch(`/oracle/${this._campaignId}/random-event`, { method: "POST" });
    this._appendResult(`
      <div class="oracle-result oracle-event">
        <strong>Random Event: ${result.focus}</strong>
        <span class="oracle-meta">${result.focus_description}</span>
        <span class="oracle-meaning">⚡ ${result.meaning}</span>
      </div>
    `);
  }

  async _degreesCheck() {
    const $el = $(this.element);
    const odds = $el.find("#oracle-odds-select").val();
    const question = $el.find("#oracle-question").val().trim();

    const result = await window.Sanctum.fetch(`/oracle/${this._campaignId}/degrees-check`, {
      method: "POST",
      body: JSON.stringify({ odds, question }),
    });

    const degreeClass = {
      "Absolute Yes": "oracle-yes-ex",
      "Yes":          "oracle-yes",
      "Maybe":        "oracle-maybe",
      "No":           "oracle-no",
      "Absolute No":  "oracle-no-ex",
    }[result.degree] || "oracle-yes";

    this._appendResult(`
      <div class="oracle-result ${degreeClass}">
        ${question ? `<em>${question}</em><br>` : ""}
        <strong>${result.degree}</strong>
        <span class="oracle-meta">Degrees · Roll ${result.roll} vs ${result.threshold} (${ODDS_LABELS[odds]}, CF ${result.chaos_factor})</span>
        ${result.random_event_triggered ? '<span class="oracle-event-flag">⚡ Random Event triggered!</span>' : ""}
      </div>
    `);

    if (result.random_event && result.random_event.meaning) {
      this._appendResult(`
        <div class="oracle-result oracle-event">
          <strong>Random Event: ${result.random_event.focus}</strong>
          <span class="oracle-meaning">⚡ ${result.random_event.meaning}</span>
        </div>
      `);
    }

    $el.find("#oracle-question").val("");
  }

  async _detailCheck() {
    const result = await window.Sanctum.fetch(`/oracle/${this._campaignId}/detail-check`, {
      method: "POST",
    });

    this._appendResult(`
      <div class="oracle-result oracle-detail">
        <strong>Detail: ${result.focus}</strong>
        <span class="oracle-meaning">🔍 ${result.meaning}</span>
        <span class="oracle-meta">CF ${result.chaos_factor} · Focus d10: ${result.focus_roll}</span>
      </div>
    `);
  }

  async _adjustChaos(delta) {
    const current = this._oracleState?.chaos_factor ?? 5;
    const newCF = Math.max(1, Math.min(9, current + delta));
    this._oracleState = await window.Sanctum.fetch(`/oracle/${this._campaignId}/chaos?chaos_factor=${newCF}`, { method: "PATCH" });
    this.render();
  }

  async _clearLog() {
    await window.Sanctum.fetch(`/oracle/${this._campaignId}/log`, { method: "DELETE" });
    this.render();
  }

  _appendResult(markup) {
    const log = $(this.element).find("#oracle-log");
    log.prepend(markup);
    log.children().slice(30).remove();
  }

  static register() {
    const addBtn = (html) => {
      const $h = $(html);
      if ($h.find(".sanctum-oracle-btn").length) return;
      const btn = $(`<button class="sanctum-oracle-btn" title="Mythic Oracle">⚄ Oracle</button>`);
      btn.click(() => new MythicOracle().render(true));
      $h.find(".header-actions").prepend(btn);
    };
    Hooks.on("renderJournalDirectory", (_app, html) => addBtn(html));
  }
}
