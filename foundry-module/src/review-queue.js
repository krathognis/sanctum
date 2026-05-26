const { ApplicationV2, HandlebarsApplicationMixin } = foundry.applications.api;
const MODULE_ID = "sanctum";

export class ReviewQueue extends HandlebarsApplicationMixin(ApplicationV2) {
  static DEFAULT_OPTIONS = {
    id: "sanctum-review",
    window: { title: "Sanctum — AI Lore Review Queue", resizable: true },
    position: { width: 520, height: 600 },
    classes: ["sanctum-review"],
  };

  static PARTS = {
    main: { template: `modules/${MODULE_ID}/templates/review-queue.hbs` },
  };

  async _prepareContext(options) {
    try {
      const pending = await window.Sanctum.fetch("/lore/pending");
      return { pending, count: pending.length, error: null };
    } catch (e) {
      return { pending: [], count: 0, error: e.message };
    }
  }

  _onRender(context, options) {
    const $el = $(this.element);
    $el.find(".review-approve").on("click", (e) => this._approve(e.currentTarget.dataset.path));
    $el.find(".review-reject").on("click", (e) => this._reject(e.currentTarget.dataset.path));
    $el.find(".review-edit").on("click", (e) => this._edit(e.currentTarget.dataset.path));
    $el.find(".review-entry").on("click", (e) => this._preview(e.currentTarget.dataset.path));
  }

  async _approve(path) {
    await window.Sanctum.fetch(`/lore/notes/${path}/approve`, { method: "POST" });
    $(this.element).find(`[data-path="${path}"]`).closest(".review-item").fadeOut(300, function () {
      $(this).remove();
    });
    ui.notifications.info(`Sanctum | Approved: ${path}`);
  }

  async _reject(path) {
    if (!confirm(`Delete vault note "${path}"? This cannot be undone.`)) return;
    await window.Sanctum.fetch(`/lore/notes/${path}`, { method: "DELETE" });
    $(this.element).find(`[data-path="${path}"]`).closest(".review-item").fadeOut(300, function () {
      $(this).remove();
    });
    ui.notifications.warn(`Sanctum | Deleted: ${path}`);
  }

  async _edit(path) {
    const note = await window.Sanctum.fetch(`/lore/notes/${path}`);
    new Dialog({
      title: `Edit — ${path}`,
      content: `<textarea id="review-edit-content" style="width:100%;height:200px">${note.content}</textarea>`,
      buttons: {
        save: {
          label: "Save",
          callback: async (html) => {
            const content = html.find("#review-edit-content").val();
            await window.Sanctum.fetch(`/lore/notes/${path}`, {
              method: "PUT",
              body: JSON.stringify({ path, content, metadata: note.metadata }),
            });
            ui.notifications.info(`Sanctum | Saved: ${path}`);
          },
        },
        cancel: { label: "Cancel" },
      },
    }).render(true);
  }

  async _preview(path) {
    const note = await window.Sanctum.fetch(`/lore/notes/${path}`);
    new Dialog({
      title: path,
      content: `<div style="max-height:400px;overflow-y:auto;white-space:pre-wrap;font-size:0.85rem">${note.content}</div>`,
      buttons: { close: { label: "Close" } },
    }).render(true);
  }

  static register() {
    const addBtn = async (html) => {
      const $h = $(html);
      if ($h.find(".sanctum-review-btn").length) return;
      try {
        const pending = await window.Sanctum.fetch("/lore/pending");
        const count = pending.length;
        const badge = count > 0 ? ` <span class="sanctum-badge">${count}</span>` : "";
        const btn = $(`<button class="sanctum-review-btn" title="AI Lore Review Queue">⚑ Review${badge}</button>`);
        btn.click(() => new ReviewQueue().render(true));
        $h.find(".header-actions").prepend(btn);
      } catch (_) {}
    };
    Hooks.on("renderJournalDirectory", (_app, html) => addBtn(html));
  }
}
