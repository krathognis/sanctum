const { ApplicationV2, HandlebarsApplicationMixin } = foundry.applications.api;
const MODULE_ID = "sanctum";

export class WorldBuilder extends HandlebarsApplicationMixin(ApplicationV2) {
  static DEFAULT_OPTIONS = {
    id: "sanctum-world-builder",
    window: { title: "Sanctum — World Builder", resizable: true },
    position: { width: 520, height: 640 },
    classes: ["sanctum-world-builder"],
  };

  static PARTS = {
    main: { template: `modules/${MODULE_ID}/templates/world-builder.hbs` },
  };

  constructor(options = {}) {
    super(options);
    this._result = null;
    this._activeTab = "world";
    this._loading = false;
  }

  async _prepareContext(options) {
    return {
      result: this._result,
      loading: this._loading,
      activeTab: this._activeTab,
      tabs: [
        { key: "world",      label: "World",      active: this._activeTab === "world" },
        { key: "society",    label: "Society",    active: this._activeTab === "society" },
        { key: "settlement", label: "Settlement", active: this._activeTab === "settlement" },
        { key: "campaign",   label: "Campaign",   active: this._activeTab === "campaign" },
        { key: "tick",       label: "Tick",       active: this._activeTab === "tick" },
      ],
    };
  }

  _onRender(context, options) {
    const $el = $(this.element);
    $el.find(".wb-tab-btn").on("click", (e) => {
      this._activeTab = e.currentTarget.dataset.tab;
      this._result = null;
      this.render();
    });
    $el.find("#wb-generate-btn").on("click", () => this._generate());
    $el.find("#wb-save-journal-btn").on("click", () => this._saveToJournal());
  }

  async _generate() {
    const $el = $(this.element);
    const seed       = $el.find("#wb-seed").val()?.trim() ?? "";
    const nameVal    = $el.find("#wb-name").val()?.trim() ?? "";
    const ctxVal     = $el.find("#wb-context").val()?.trim() ?? "";
    const campaignId = $el.find("#wb-campaign-id").val()?.trim() ?? "";
    const system     = window.Sanctum.system;

    if (this._activeTab === "tick" && !campaignId) {
      this._result = { error: "Campaign ID is required for World Tick. Set it in Module Settings → Active Campaign ID." };
      this.render();
      return;
    }

    this._loading = true;
    this._result  = null;
    this.render();

    try {
      const endpoints = {
        world:      "/world/setup",
        society:    "/world/society",
        settlement: "/world/settlement",
        campaign:   "/world/campaign",
        tick:       "/world/tick",
      };

      const bodies = {
        world:      { system, seed, ai_expand: true },
        society:    { system, seed, name: nameVal, ai_expand: true },
        settlement: { system, seed, name: nameVal, society: ctxVal, ai_expand: true },
        campaign:   { system, seed, world_context: ctxVal, ai_expand: true },
        tick:       { system, campaign_id: campaignId, ai_expand: true },
      };

      this._result = await window.Sanctum.fetch(endpoints[this._activeTab], {
        method: "POST",
        body: JSON.stringify(bodies[this._activeTab]),
      });
    } catch (err) {
      this._result = { error: err.message };
    }

    this._loading = false;
    this.render();
  }

  async _saveToJournal() {
    if (!this._result || this._result.error) return;

    const tab   = this._activeTab;
    const r     = this._result;
    const defaultTitle = tab === "tick" ? "World Tick — Month Summary" : `${tab.charAt(0).toUpperCase() + tab.slice(1)} — Generated`;
    const title = r.name || defaultTitle;

    let content = `<h2>${title}</h2>`;

    if (tab === "world") {
      content += `<p><strong>Sub-genre:</strong> ${r.subgenre}</p>`;
      content += `<p><strong>Mythology:</strong> ${r.mythology}</p>`;
      content += `<p><strong>Magic:</strong> ${r.magic}</p>`;
      content += `<p><strong>Threats:</strong> ${r.threats?.join("; ")}</p>`;
      content += `<p><strong>Tone:</strong> ${r.tone}</p>`;
      if (r.description) content += `<hr><p>${r.description.replace(/\n/g, "<br>")}</p>`;
    } else if (tab === "society") {
      content += `<p><strong>Origin:</strong> ${r.origin}</p>`;
      content += `<p><strong>Productivity:</strong> ${r.productivity}</p>`;
      content += `<p><strong>Defense:</strong> ${r.defense}</p>`;
      content += `<p><strong>Culture:</strong> ${r.culture}</p>`;
      content += `<p><strong>Current Event:</strong> ${r.current_event}</p>`;
      if (r.description) content += `<hr><p>${r.description.replace(/\n/g, "<br>")}</p>`;
    } else if (tab === "settlement") {
      content += `<p><strong>Identity:</strong> ${r.identity}</p>`;
      if (r.districts?.length) {
        content += `<p><strong>Districts:</strong></p><ol>`;
        r.districts.forEach(d => { content += `<li>${d}</li>`; });
        content += `</ol>`;
      }
      if (r.landmarks?.length) {
        content += `<p><strong>Landmarks:</strong></p><ol>`;
        r.landmarks.forEach(l => { content += `<li>${l}</li>`; });
        content += `</ol>`;
      }
      if (r.description) content += `<hr><p>${r.description.replace(/\n/g, "<br>")}</p>`;
    } else if (tab === "campaign") {
      content += `<p><strong>Hook:</strong> ${r.hook}</p>`;
      content += `<p><strong>Goal:</strong> ${r.goal}</p>`;
      content += `<p><strong>Rival:</strong> ${r.rival}</p>`;
      if (r.influences?.length) {
        content += `<p><strong>Influences:</strong></p><ul>`;
        r.influences.forEach(i => { content += `<li>${i}</li>`; });
        content += `</ul>`;
      }
      if (r.description) content += `<hr><p>${r.description.replace(/\n/g, "<br>")}</p>`;
    } else if (tab === "tick") {
      content += `<p><strong>World Event:</strong> ${r.world_event}</p>`;
      if (r.faction_events?.length) {
        content += `<p><strong>Faction Events:</strong></p><ul>`;
        r.faction_events.forEach(f => { content += `<li><strong>${f.faction_name}</strong> — ${f.event}</li>`; });
        content += `</ul>`;
      }
      if (r.description) content += `<hr><p>${r.description.replace(/\n/g, "<br>")}</p>`;
    }

    await JournalEntry.create({
      name: title,
      pages: [{ name: "Content", type: "text", text: { content, format: 1 } }],
    });
    ui.notifications.info(`Sanctum | Saved "${title}" to Journal.`);
  }

  static register() {
    const addBtn = (html) => {
      const $h = $(html);
      if ($h.find(".sanctum-wb-btn").length) return;
      const btn = $(`<button class="sanctum-wb-btn" title="World Builder">⊕ World</button>`);
      btn.click(() => new WorldBuilder().render(true));
      $h.find(".header-actions").append(btn);
    };
    Hooks.on("renderJournalDirectory", (_app, html) => addBtn(html));
  }
}
