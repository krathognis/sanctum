const MODULE_ID = "sanctum";

export class DialogPanel extends Application {
  static get defaultOptions() {
    return foundry.utils.mergeObject(super.defaultOptions, {
      id: "sanctum-dialog",
      title: "Sanctum — NPC Dialog",
      template: `modules/${MODULE_ID}/templates/dialog-panel.hbs`,
      width: 460,
      height: 620,
      resizable: true,
      classes: ["sanctum-dialog"],
    });
  }

  constructor(options = {}) {
    super(options);
    this._history = [];       // { role: "player"|"npc", text: string }[]
    this._npcName = options.npcName ?? "";
    this._vaultPath = options.vaultPath ?? null;
  }

  getData() {
    return {
      npcName: this._npcName,
      history: this._history,
      system: game.settings.get(MODULE_ID, "activeSystem"),
    };
  }

  activateListeners(html) {
    super.activateListeners(html);
    html.find("#dialog-send").click(() => this._send(html));
    html.find("#dialog-input").on("keydown", (e) => {
      if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        this._send(html);
      }
    });
    html.find("#dialog-clear").click(() => this._clearHistory(html));
    html.find("#dialog-save").click(() => this._saveToJournal());
  }

  async _send(html) {
    const input = html.find("#dialog-input");
    const text = input.val().trim();
    if (!text) return;

    const npcName = html.find("#dialog-npc-name").val().trim() || this._npcName || "NPC";
    this._npcName = npcName;
    input.val("").prop("disabled", true);

    this._appendMessage("You", text, html);
    this._history.push({ role: "player", text });

    try {
      const data = await window.Sanctum.fetch("/ai/dialog", {
        method: "POST",
        body: JSON.stringify({
          npc_name: npcName,
          npc_vault_path: this._vaultPath,
          history: this._history.slice(-12),
          player_input: text,
          system: window.Sanctum.system,
        }),
      });

      this._history.push({ role: "npc", text: data.response });
      this._appendMessage(npcName, data.response, html, "npc");
    } catch (e) {
      this._appendMessage("Error", e.message, html, "error");
    } finally {
      input.prop("disabled", false).focus();
    }
  }

  _appendMessage(from, text, html, cls = "player") {
    const log = html.find("#dialog-log");
    log.append(
      `<div class="dialog-msg dialog-msg--${cls}">
        <strong>${from}:</strong> <span>${text}</span>
      </div>`
    );
    log.scrollTop(log[0].scrollHeight);
  }

  _clearHistory(html) {
    this._history = [];
    html.find("#dialog-log").empty();
  }

  async _saveToJournal() {
    if (!this._history.length) return;
    const lines = this._history.map(
      (t) => `<p><strong>${t.role === "player" ? "Player" : this._npcName}:</strong> ${t.text}</p>`
    );
    await JournalEntry.create({
      name: `[Dialog] ${this._npcName}`,
      pages: [{
        name: `Conversation with ${this._npcName}`,
        type: "text",
        text: { content: lines.join("\n"), format: 1 },
      }],
    });
    ui.notifications.info(`Sanctum | Dialog saved to journal.`);
  }

  /**
   * Open dialog panel pre-loaded with an actor from the canvas.
   */
  static openForActor(actor) {
    const vaultPath = actor.getFlag(MODULE_ID, "vaultPath") ?? null;
    new DialogPanel({ npcName: actor.name, vaultPath }).render(true);
  }

  static register() {
    // Right-click actor in sidebar → Talk to NPC
    Hooks.on("getActorDirectoryEntryContext", (_html, options) => {
      options.push({
        name: "Sanctum: Talk to NPC",
        icon: "<i class='fas fa-comments'></i>",
        condition: (li) => !!li.data("documentId"),
        callback: (li) => {
          const actor = game.actors.get(li.data("documentId"));
          if (actor) DialogPanel.openForActor(actor);
        },
      });
    });

    // Right-click token on canvas → Talk to NPC
    Hooks.on("getTokenContextMenuOptions", (token, options) => {
      options.push({
        name: "Sanctum: Talk to NPC",
        icon: "<i class='fas fa-comments'></i>",
        condition: () => !!token.actor,
        callback: () => DialogPanel.openForActor(token.actor),
      });
    });
  }
}
