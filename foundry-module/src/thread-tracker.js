const MODULE_ID = "sanctum";

export class ThreadTracker extends Application {
  static get defaultOptions() {
    return foundry.utils.mergeObject(super.defaultOptions, {
      id: "sanctum-threads",
      title: "Sanctum — Thread Tracker",
      template: `modules/${MODULE_ID}/templates/thread-tracker.hbs`,
      width: 540,
      height: 660,
      resizable: true,
      classes: ["sanctum-threads"],
    });
  }

  constructor(options = {}) {
    super(options);
    this._campaignId = options.campaignId ?? null;
    this._filter = "open";
  }

  async getData() {
    if (!this._campaignId) {
      const campaigns = await window.Sanctum.fetch("/campaigns");
      return { campaigns, threads: [], campaignId: null, filter: this._filter };
    }
    try {
      const url = `/sessions/threads/campaign/${this._campaignId}${this._filter !== "all" ? `?status=${this._filter}` : ""}`;
      const threads = await window.Sanctum.fetch(url);
      // Fetch events for each thread
      const withEvents = await Promise.all(threads.map(async (t) => {
        try {
          const events = await window.Sanctum.fetch(`/sessions/threads/${t.id}/events`);
          return { ...t, events };
        } catch (_) {
          return { ...t, events: [] };
        }
      }));
      return { threads: withEvents, campaignId: this._campaignId, campaigns: [], filter: this._filter };
    } catch (e) {
      return { threads: [], campaignId: this._campaignId, campaigns: [], filter: this._filter, error: e.message };
    }
  }

  activateListeners(html) {
    super.activateListeners(html);
    html.find("#thread-campaign-select").change((e) => {
      this._campaignId = e.target.value || null;
      this.render();
    });
    html.find(".thread-filter-btn").click((e) => {
      this._filter = e.currentTarget.dataset.filter;
      this.render();
    });
    html.find(".thread-add-btn").click(() => this._addThread(html));
    html.find(".thread-close-btn").click((e) => this._closeThread(e.currentTarget.dataset.id));
    html.find(".thread-reopen-btn").click((e) => this._reopenThread(e.currentTarget.dataset.id));
    html.find(".thread-event-btn").click((e) => this._addEvent(e.currentTarget.dataset.id, e.currentTarget.dataset.title));
    html.find(".thread-expand-btn").click((e) => {
      html.find(`#thread-events-${e.currentTarget.dataset.id}`).toggleClass("hidden");
    });
  }

  async _addThread(html) {
    const title = await this._prompt("Thread title:");
    if (!title) return;
    await window.Sanctum.fetch("/sessions/threads", {
      method: "POST",
      body: JSON.stringify({ title }),
    }, { params: { campaign_id: this._campaignId } });
    // The API expects campaign_id as query param
    await window.Sanctum.fetch(`/sessions/threads?campaign_id=${this._campaignId}`, {
      method: "POST",
      body: JSON.stringify({ title }),
    });
    this.render();
  }

  async _closeThread(id) {
    await window.Sanctum.fetch(`/sessions/threads/${id}/close`, { method: "POST" });
    this.render();
  }

  async _reopenThread(id) {
    await window.Sanctum.fetch(`/sessions/threads/${id}/reopen`, { method: "POST" });
    this.render();
  }

  async _addEvent(threadId, title) {
    const text = await this._prompt(`Update for "${title}":`);
    if (!text) return;
    await window.Sanctum.fetch(`/sessions/threads/${threadId}/events`, {
      method: "POST",
      body: JSON.stringify({ text }),
    });
    this.render();
  }

  _prompt(message) {
    return new Promise((resolve) => {
      new Dialog({
        title: "Sanctum",
        content: `<p>${message}</p><input id="sanctum-prompt-input" type="text" style="width:100%" />`,
        buttons: {
          ok: { label: "OK", callback: (html) => resolve(html.find("#sanctum-prompt-input").val().trim()) },
          cancel: { label: "Cancel", callback: () => resolve(null) },
        },
      }).render(true);
    });
  }

  static register() {
    const addBtn = (html) => {
      const $h = $(html);
      if ($h.find(".sanctum-thread-btn").length) return;
      const btn = $(`<button class="sanctum-thread-btn" title="Thread Tracker">↯ Threads</button>`);
      btn.click(() => new ThreadTracker().render(true));
      $h.find(".header-actions").append(btn);
    };
    Hooks.on("renderJournalDirectory", (_app, html) => addBtn(html));
  }
}
