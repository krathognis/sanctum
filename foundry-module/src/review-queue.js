const MODULE_ID = "sanctum";

export class ReviewQueue extends Application {
  static get defaultOptions() {
    return foundry.utils.mergeObject(super.defaultOptions, {
      id: "sanctum-review",
      title: "Sanctum — AI Lore Review Queue",
      template: `modules/${MODULE_ID}/templates/review-queue.hbs`,
      width: 520,
      height: 600,
      resizable: true,
      classes: ["sanctum-review"],
    });
  }

  async getData() {
    try {
      const pending = await window.Sanctum.fetch("/lore/pending");
      return { pending, count: pending.length, error: null };
    } catch (e) {
      return { pending: [], count: 0, error: e.message };
    }
  }

  activateListeners(html) {
    super.activateListeners(html);
    html.find(".review-approve").click((e) => this._approve(e.currentTarget.dataset.path, html));
    html.find(".review-reject").click((e) => this._reject(e.currentTarget.dataset.path, html));
    html.find(".review-edit").click((e) => this._edit(e.currentTarget.dataset.path));
    html.find(".review-entry").click((e) => this._preview(e.currentTarget.dataset.path));
  }

  async _approve(path, html) {
    await window.Sanctum.fetch(`/lore/notes/${path}/approve`, { method: "POST" });
    html.find(`[data-path="${path}"]`).closest(".review-item").fadeOut(300, function () {
      $(this).remove();
    });
    ui.notifications.info(`Sanctum | Approved: ${path}`);
  }

  async _reject(path, html) {
    if (!confirm(`Delete vault note "${path}"? This cannot be undone.`)) return;
    await window.Sanctum.fetch(`/lore/notes/${path}`, { method: "DELETE" });
    html.find(`[data-path="${path}"]`).closest(".review-item").fadeOut(300, function () {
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
      } catch (_) {
        // Backend not reachable — skip badge
      }
    };
    Hooks.on("renderJournalDirectory", (_app, html) => addBtn(html));
  }
}
