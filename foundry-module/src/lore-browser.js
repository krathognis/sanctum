const MODULE_ID = "sanctum";

export class LoreBrowser extends Application {
  static get defaultOptions() {
    return foundry.utils.mergeObject(super.defaultOptions, {
      id: "sanctum-lore",
      title: "Sanctum — Lore Browser",
      template: `modules/${MODULE_ID}/templates/lore-browser.hbs`,
      width: 500,
      height: 650,
      resizable: true,
      classes: ["sanctum-lore"],
    });
  }

  async getData() {
    try {
      const [npcs, locations, sessions] = await Promise.all([
        window.Sanctum.fetch("/lore/npcs"),
        window.Sanctum.fetch("/lore/locations"),
        window.Sanctum.fetch("/lore/sessions"),
      ]);
      return { npcs, locations, sessions, error: null };
    } catch (e) {
      return { npcs: [], locations: [], sessions: [], error: e.message };
    }
  }

  activateListeners(html) {
    super.activateListeners(html);
    html.find(".lore-entry").click((e) => this._openNote(e.currentTarget.dataset.path));
    html.find("#lore-search-btn").click(() => this._search(html));
  }

  async _openNote(path) {
    const note = await window.Sanctum.fetch(`/lore/notes/${path}`);
    new Dialog({
      title: path,
      content: `<pre style="white-space:pre-wrap">${note.content}</pre>`,
      buttons: { ok: { label: "Close" } },
    }).render(true);
  }

  async _search(html) {
    const q = html.find("#lore-search").val().trim();
    if (!q) return;
    const results = await window.Sanctum.fetch(`/lore/search?q=${encodeURIComponent(q)}`);
    const list = html.find("#lore-results");
    list.empty();
    results.forEach((r) => {
      list.append(
        `<li class="lore-entry" data-path="${r.path}">
          <strong>${r.path}</strong><br/><em>${r.excerpt}</em>
        </li>`
      );
    });
    list.find(".lore-entry").click((e) => this._openNote(e.currentTarget.dataset.path));
  }

  static register() {
    const addBtn = (html) => {
      const $h = $(html);
      if ($h.find(".sanctum-lore-btn").length) return;
      const btn = $(`<button class="sanctum-lore-btn">📚 Vault</button>`);
      btn.click(() => new LoreBrowser().render(true));
      $h.find(".header-actions").prepend(btn);
    };
    Hooks.on("renderJournalDirectory", (_app, html) => addBtn(html));
  }
}
