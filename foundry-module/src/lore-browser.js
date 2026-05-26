const { ApplicationV2, HandlebarsApplicationMixin } = foundry.applications.api;
const MODULE_ID = "sanctum";

export class LoreBrowser extends HandlebarsApplicationMixin(ApplicationV2) {
  static DEFAULT_OPTIONS = {
    id: "sanctum-lore",
    window: { title: "Sanctum — Lore Browser", resizable: true },
    position: { width: 500, height: 650 },
    classes: ["sanctum-lore"],
  };

  static PARTS = {
    main: { template: `modules/${MODULE_ID}/templates/lore-browser.hbs` },
  };

  async _prepareContext(options) {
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

  _onRender(context, options) {
    const $el = $(this.element);
    $el.find(".lore-entry").on("click", (e) => this._openNote(e.currentTarget.dataset.path));
    $el.find("#lore-search-btn").on("click", () => this._search());
  }

  async _openNote(path) {
    const note = await window.Sanctum.fetch(`/lore/notes/${path}`);
    new Dialog({
      title: path,
      content: `<pre style="white-space:pre-wrap">${note.content}</pre>`,
      buttons: { ok: { label: "Close" } },
    }).render(true);
  }

  async _search() {
    const $el = $(this.element);
    const q = $el.find("#lore-search").val().trim();
    if (!q) return;
    const results = await window.Sanctum.fetch(`/lore/search?q=${encodeURIComponent(q)}`);
    const list = $el.find("#lore-results");
    list.empty();
    results.forEach((r) => {
      list.append(
        `<li class="lore-entry" data-path="${r.path}">
          <strong>${r.path}</strong><br/><em>${r.excerpt}</em>
        </li>`
      );
    });
    list.find(".lore-entry").on("click", (e) => this._openNote(e.currentTarget.dataset.path));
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
