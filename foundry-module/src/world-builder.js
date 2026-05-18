const MODULE_ID = "sanctum";

export class WorldBuilder extends Application {
  static get defaultOptions() {
    return foundry.utils.mergeObject(super.defaultOptions, {
      id: "sanctum-world-builder",
      title: "Sanctum — World Builder",
      template: `modules/${MODULE_ID}/templates/world-builder.hbs`,
      width: 520,
      height: 640,
      resizable: true,
      classes: ["sanctum-world-builder"],
    });
  }

  constructor(options = {}) {
    super(options);
    this._result = null;
    this._activeTab = "world";
    this._loading = false;
  }

  getData() {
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

  activateListeners(html) {
    super.activateListeners(html);
    html.find(".wb-tab-btn").click((e) => {
      this._activeTab = e.currentTarget.dataset.tab;
      this._result = null;
      this.render();
    });
    html.find("#wb-generate-btn").click(() => this._generate(html));
    html.find("#wb-save-journal-btn").click(() => this._saveToJournal());
  }

  async _generate(html) {
    const seed       = html.find("#wb-seed").val()?.trim() ?? "";
    const nameVal    = html.find("#wb-name").val()?.trim() ?? "";
    const ctxVal     = html.find("#wb-context").val()?.trim() ?? "";
    const campaignId = html.find("#wb-campaign-id").val()?.trim() ?? "";
    const system     = window.Sanctum.system;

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
