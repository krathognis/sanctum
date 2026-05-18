const MODULE_ID = "sanctum";

const HANDOUT_TYPES = [
  { value: "location",  label: "Location",           vaultFolder: "Locations" },
  { value: "npc",       label: "NPC",                vaultFolder: "NPCs" },
  { value: "item",      label: "Item / Treasure",    vaultFolder: "World" },
  { value: "rumor",     label: "Rumor / Hook",       vaultFolder: "Sessions" },
  { value: "document",  label: "In-World Document",  vaultFolder: "World" },
  { value: "faction",   label: "Faction",            vaultFolder: "Factions" },
];

export class HandoutManager extends Application {
  static get defaultOptions() {
    return foundry.utils.mergeObject(super.defaultOptions, {
      id: "sanctum-handouts",
      title: "Sanctum — AI Handout Generator",
      template: `modules/${MODULE_ID}/templates/handout-manager.hbs`,
      width: 480,
      height: "auto",
      resizable: true,
      classes: ["sanctum-handouts"],
    });
  }

  getData() {
    return {
      system: game.settings.get(MODULE_ID, "activeSystem"),
      handoutTypes: HANDOUT_TYPES,
      autoCommit: game.settings.get(MODULE_ID, "autoCommitLore"),
    };
  }

  activateListeners(html) {
    super.activateListeners(html);
    html.find("#handout-generate").click(() => this._generate(html));
    html.find("#handout-to-journal").click(() => this._pushToJournal(html));
  }

  async _generate(html) {
    const type = html.find("#handout-type").val();
    const name = html.find("#handout-name").val().trim();
    const context = html.find("#handout-context").val().trim();

    if (!name) return ui.notifications.warn("Enter a name.");

    const btn = html.find("#handout-generate").prop("disabled", true).text("Generating…");

    try {
      let result;
      if (type === "npc") {
        result = await window.Sanctum.expandNPC(name, "NPC", { context });
      } else if (type === "location") {
        result = await window.Sanctum.expandLocation(name, "dungeon", { context });
      } else {
        result = await window.Sanctum.fetch("/ai/handout", {
          method: "POST",
          body: JSON.stringify({ type, name, context, system: window.Sanctum.system }),
        });
      }

      html.find("#handout-preview").val(result.result).prop("disabled", false);
      html.find("#handout-to-journal").prop("disabled", false);
      this._lastResult = { type, name, content: result.result };
    } catch (e) {
      ui.notifications.error(`Sanctum | ${e.message}`);
    } finally {
      btn.prop("disabled", false).text("Generate");
    }
  }

  async _pushToJournal(html) {
    if (!this._lastResult) return;
    const { type, name, content } = this._lastResult;
    const writeVault = html.find("#handout-vault").is(":checked");

    // Create Foundry JournalEntry
    const entry = await JournalEntry.create({
      name: `[Sanctum] ${name}`,
      pages: [{
        name,
        type: "text",
        text: {
          content: `<p>${content.replace(/\n\n/g, "</p><p>").replace(/\n/g, "<br>")}</p>`,
          format: 1,
        },
      }],
    });
    ui.notifications.info(`Sanctum | Journal entry "${name}" created.`);

    // Open the new journal entry
    entry.sheet.render(true);

    // Optionally write to Obsidian vault
    if (writeVault) {
      const typeInfo = HANDOUT_TYPES.find((t) => t.value === type) ?? HANDOUT_TYPES[0];
      const path = `${typeInfo.vaultFolder}/${name}.md`;
      const autoCommit = game.settings.get(MODULE_ID, "autoCommitLore");

      await window.Sanctum.fetch(`/lore/generate`, {
        method: "POST",
        body: JSON.stringify({
          prompt: content, // content is already generated — treat as the note body directly
          path,
          system: window.Sanctum.system,
          metadata: { name, type, ai_generated: true },
          auto_commit: autoCommit,
        }),
      });
      ui.notifications.info(`Sanctum | Vault note created: ${path}`);
    }
  }

  static register() {
    const addBtn = (html) => {
      const $h = $(html);
      if ($h.find(".sanctum-handout-btn").length) return;
      const btn = $(`<button class="sanctum-handout-btn" title="AI Handout Generator">✦ AI Handout</button>`);
      btn.click(() => new HandoutManager().render(true));
      $h.find(".header-actions").prepend(btn);
    };
    Hooks.on("renderJournalDirectory", (_app, html) => addBtn(html));
  }
}
