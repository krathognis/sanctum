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

export class MythicOracle extends Application {
  static get defaultOptions() {
    return foundry.utils.mergeObject(super.defaultOptions, {
      id: "sanctum-oracle",
      title: "Sanctum — Mythic Oracle",
      template: `modules/${MODULE_ID}/templates/mythic-oracle.hbs`,
      width: 480,
      height: 660,
      resizable: true,
      classes: ["sanctum-oracle"],
    });
  }

  constructor(options = {}) {
    super(options);
    this._campaignId = options.campaignId ?? null;
    this._state = null;
    this._log = [];
  }

  async getData() {
    if (!this._campaignId) {
      const campaigns = await window.Sanctum.fetch("/campaigns");
      return { campaigns, state: null, log: [], campaignId: null, oddsOptions: ODDS_LABELS };
    }
    try {
      this._state = await window.Sanctum.fetch(`/oracle/${this._campaignId}`);
      const logData = await window.Sanctum.fetch(`/oracle/${this._campaignId}/log`);
      this._log = logData.log.slice(0, 20);
    } catch (e) {
      if (e.message.includes("404")) {
        return { state: null, log: [], campaignId: this._campaignId, campaigns: [], needsInit: true, oddsOptions: ODDS_LABELS };
      }
    }
    return {
      state: this._state,
      log: this._log,
      campaignId: this._campaignId,
      campaigns: [],
      oddsOptions: ODDS_LABELS,
      needsInit: false,
    };
  }

  activateListeners(html) {
    super.activateListeners(html);
    html.find("#oracle-campaign-select").change((e) => {
      this._campaignId = e.target.value || null;
      this.render();
    });
    html.find("#oracle-init-btn").click(() => this._initOracle());
    html.find("#oracle-fate-btn").click(() => this._fateCheck(html));
    html.find("#oracle-scene-btn").click(() => this._sceneCheck(html));
    html.find("#oracle-event-btn").click(() => this._randomEvent(html));
    html.find("#oracle-chaos-up").click(() => this._adjustChaos(1));
    html.find("#oracle-chaos-down").click(() => this._adjustChaos(-1));
    html.find("#oracle-clear-log").click(() => this._clearLog());
    html.find("#oracle-degrees-btn").click(() => this._degreesCheck(html));
    html.find("#oracle-detail-btn").click(() => this._detailCheck(html));
  }

  async _initOracle() {
    await window.Sanctum.fetch("/oracle/", {
      method: "POST",
      body: JSON.stringify({ campaign_id: this._campaignId }),
    });
    this.render();
  }

  async _fateCheck(html) {
    const odds = html.find("#oracle-odds-select").val();
    const question = html.find("#oracle-question").val().trim();

    const result = await window.Sanctum.fetch(`/oracle/${this._campaignId}/fate-check`, {
      method: "POST",
      body: JSON.stringify({ odds, question }),
    });

    const cls = ANSWER_CLASS[result.answer] || "oracle-yes";
    this._appendResult(html, `
      <div class="oracle-result ${cls}">
        ${question ? `<em>${question}</em><br>` : ""}
        <strong>${result.answer}</strong>
        <span class="oracle-meta">Roll ${result.roll} vs ${result.threshold} (${ODDS_LABELS[odds]}, CF ${result.chaos_factor})</span>
        ${result.random_event_triggered ? '<span class="oracle-event-flag">⚡ Random Event triggered!</span>' : ""}
      </div>
    `);

    if (result.random_event_triggered) {
      await this._randomEvent(html);
    }

    html.find("#oracle-question").val("");
    this._state = await window.Sanctum.fetch(`/oracle/${this._campaignId}`);
    html.find(".oracle-cf-value").text(this._state.chaos_factor);
  }

  async _sceneCheck(html) {
    const result = await window.Sanctum.fetch(`/oracle/${this._campaignId}/scene-check`, {
      method: "POST",
      body: JSON.stringify({}),
    });

    const cls = SCENE_CLASS[result.outcome] || "oracle-yes";
    this._appendResult(html, `
      <div class="oracle-result ${cls}">
        <strong>Scene ${result.scene_number}: ${result.outcome.replace("_", " ").toUpperCase()}</strong>
        <span class="oracle-meta">${result.description} (Roll ${result.roll} vs CF ${result.chaos_factor})</span>
      </div>
    `);

    this._state = await window.Sanctum.fetch(`/oracle/${this._campaignId}`);
    html.find(".oracle-cf-value").text(this._state.chaos_factor);
    html.find(".oracle-scene-value").text(this._state.scene_number);
  }

  async _randomEvent(html) {
    const result = await window.Sanctum.fetch(`/oracle/${this._campaignId}/random-event`, { method: "POST" });
    this._appendResult(html, `
      <div class="oracle-result oracle-event">
        <strong>Random Event: ${result.focus}</strong>
        <span class="oracle-meta">${result.focus_description}</span>
        <span class="oracle-meaning">⚡ ${result.meaning}</span>
      </div>
    `);
  }

  async _degreesCheck(html) {
    const odds = html.find("#oracle-odds-select").val();
    const question = html.find("#oracle-question").val().trim();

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

    this._appendResult(html, `
      <div class="oracle-result ${degreeClass}">
        ${question ? `<em>${question}</em><br>` : ""}
        <strong>${result.degree}</strong>
        <span class="oracle-meta">Degrees · Roll ${result.roll} vs ${result.threshold} (${ODDS_LABELS[odds]}, CF ${result.chaos_factor})</span>
        ${result.random_event_triggered ? '<span class="oracle-event-flag">⚡ Random Event triggered!</span>' : ""}
      </div>
    `);

    if (result.random_event && result.random_event.meaning) {
      this._appendResult(html, `
        <div class="oracle-result oracle-event">
          <strong>Random Event: ${result.random_event.focus}</strong>
          <span class="oracle-meaning">⚡ ${result.random_event.meaning}</span>
        </div>
      `);
    }

    html.find("#oracle-question").val("");
  }

  async _detailCheck(html) {
    const result = await window.Sanctum.fetch(`/oracle/${this._campaignId}/detail-check`, {
      method: "POST",
    });

    this._appendResult(html, `
      <div class="oracle-result oracle-detail">
        <strong>Detail: ${result.focus}</strong>
        <span class="oracle-meaning">🔍 ${result.meaning}</span>
        <span class="oracle-meta">CF ${result.chaos_factor} · Focus d10: ${result.focus_roll}</span>
      </div>
    `);
  }

  async _adjustChaos(delta) {
    const current = this._state?.chaos_factor ?? 5;
    const newCF = Math.max(1, Math.min(9, current + delta));
    this._state = await window.Sanctum.fetch(`/oracle/${this._campaignId}/chaos?chaos_factor=${newCF}`, { method: "PATCH" });
    this.render();
  }

  async _clearLog() {
    await window.Sanctum.fetch(`/oracle/${this._campaignId}/log`, { method: "DELETE" });
    this.render();
  }

  _appendResult(html, markup) {
    const log = html.find("#oracle-log");
    log.prepend(markup);
    // Trim to 30 entries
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
