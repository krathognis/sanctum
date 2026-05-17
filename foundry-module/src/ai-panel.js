const MODULE_ID = "sanctum";

export class SanctumPanel extends Application {
  static get defaultOptions() {
    return foundry.utils.mergeObject(super.defaultOptions, {
      id: "sanctum-panel",
      title: "Sanctum — AI Assistant",
      template: `modules/${MODULE_ID}/templates/ai-panel.hbs`,
      width: 420,
      height: 600,
      resizable: true,
      classes: ["sanctum-panel"],
    });
  }

  getData() {
    return {
      system: game.settings.get(MODULE_ID, "activeSystem"),
      history: this._history ?? [],
    };
  }

  activateListeners(html) {
    super.activateListeners(html);
    html.find("#sanctum-submit").click(() => this._onSubmit(html));
    html.find("#sanctum-input").on("keydown", (e) => {
      if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        this._onSubmit(html);
      }
    });
    html.find(".sanctum-quick-btn").click((e) => {
      const type = e.currentTarget.dataset.type;
      this._quickExpand(type, html);
    });
  }

  async _onSubmit(html) {
    const input = html.find("#sanctum-input");
    const prompt = input.val().trim();
    if (!prompt) return;

    input.val("").prop("disabled", true);
    this._appendMessage("You", prompt, html);

    try {
      const data = await window.Sanctum.fetch("/ai/query", {
        method: "POST",
        body: JSON.stringify({
          prompt,
          system: window.Sanctum.system,
          context: this._buildContext(),
        }),
      });
      this._appendMessage("Sanctum", data.result, html);
    } catch (err) {
      this._appendMessage("Error", err.message, html);
    } finally {
      input.prop("disabled", false).focus();
    }
  }

  async _quickExpand(type, html) {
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

    if (result) this._appendMessage("Sanctum", result.result, html);
  }

  _buildContext() {
    return {
      scene: canvas.scene?.name,
      party: game.users?.contents.map((u) => u.name),
    };
  }

  _appendMessage(from, text, html) {
    this._history = this._history ?? [];
    this._history.push({ from, text });
    const log = html.find("#sanctum-log");
    log.append(`<div class="sanctum-msg"><strong>${from}:</strong> ${text}</div>`);
    log.scrollTop(log[0].scrollHeight);
  }

  static register() {
    const btn = $(`<button class="sanctum-open-btn" title="Sanctum AI">⚗</button>`);
    btn.click(() => new SanctumPanel().render(true));
    $("#controls").append(btn);
  }
}
