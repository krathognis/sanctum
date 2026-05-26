const { ApplicationV2, HandlebarsApplicationMixin } = foundry.applications.api;
const MODULE_ID = "sanctum";

export class SanctumPanel extends HandlebarsApplicationMixin(ApplicationV2) {
  static DEFAULT_OPTIONS = {
    id: "sanctum-panel",
    window: { title: "Sanctum — AI Assistant", resizable: true },
    position: { width: 420, height: 600 },
    classes: ["sanctum-panel"],
  };

  static PARTS = {
    main: { template: `modules/${MODULE_ID}/templates/ai-panel.hbs` },
  };

  async _prepareContext(options) {
    return {
      system: game.settings.get(MODULE_ID, "activeSystem"),
      history: this._history ?? [],
    };
  }

  _onRender(context, options) {
    const $el = $(this.element);
    $el.find("#sanctum-submit").on("click", () => this._onSubmit());
    $el.find("#sanctum-input").on("keydown", (e) => {
      if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        this._onSubmit();
      }
    });
    $el.find(".sanctum-quick-btn").on("click", (e) => {
      this._quickExpand(e.currentTarget.dataset.type);
    });
    // Scroll log to bottom on render
    const log = $el.find("#sanctum-log")[0];
    if (log) log.scrollTop = log.scrollHeight;
  }

  async _onSubmit() {
    const $el = $(this.element);
    const input = $el.find("#sanctum-input");
    const prompt = input.val().trim();
    if (!prompt) return;

    input.val("").prop("disabled", true);
    this._appendMessage("You", prompt);

    try {
      const data = await window.Sanctum.fetch("/ai/query", {
        method: "POST",
        body: JSON.stringify({
          prompt,
          system: window.Sanctum.system,
          context: this._buildContext(),
        }),
      });
      this._appendMessage("Sanctum", data.result);
    } catch (err) {
      this._appendMessage("Error", err.message);
    } finally {
      input.prop("disabled", false).focus();
    }
  }

  async _quickExpand(type) {
    let result;
    const context = this._buildContext();

    if (type === "scene") {
      const desc = canvas.scene?.name ?? "current scene";
      result = await window.Sanctum.expandScene(desc, context);
    } else if (type === "token") {
      const token = canvas.tokens?.controlled[0];
      if (!token) return ui.notifications.warn("Select a token first.");
      result = await window.Sanctum.expandNPC(token.name, "NPC", context);
    } else if (type === "location") {
      const scene = canvas.scene?.name ?? "current location";
      result = await window.Sanctum.expandLocation(scene, "dungeon", context);
    }

    if (result) this._appendMessage("Sanctum", result.result);
  }

  _buildContext() {
    return {
      scene: canvas.scene?.name,
      party: game.users?.contents.map((u) => u.name),
    };
  }

  _appendMessage(from, text) {
    this._history = this._history ?? [];
    this._history.push({ from, text });
    const $el = $(this.element);
    const log = $el.find("#sanctum-log");
    log.append(`<div class="sanctum-msg"><strong>${from}:</strong> ${text}</div>`);
    log[0].scrollTop = log[0].scrollHeight;
  }

  static register() {
    const addBtn = (html) => {
      const $h = $(html);
      if ($h.find(".sanctum-open-btn").length) return;
      const btn = $(`<button class="sanctum-open-btn" title="Sanctum AI">⚗ AI</button>`);
      btn.click(() => new SanctumPanel().render(true));
      $h.find(".header-actions").prepend(btn);
    };
    Hooks.on("renderJournalDirectory", (_app, html) => addBtn(html));
  }
}
