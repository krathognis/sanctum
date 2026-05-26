const { ApplicationV2, HandlebarsApplicationMixin } = foundry.applications.api;
const MODULE_ID = "sanctum";

export class DialogPanel extends HandlebarsApplicationMixin(ApplicationV2) {
  static DEFAULT_OPTIONS = {
    id: "sanctum-dialog",
    window: { title: "Sanctum — NPC Dialog", resizable: true },
    position: { width: 460, height: 620 },
    classes: ["sanctum-dialog"],
  };

  static PARTS = {
    main: { template: `modules/${MODULE_ID}/templates/dialog-panel.hbs` },
  };

  constructor(options = {}) {
    super(options);
    this._history = [];
    this._npcName = options.npcName ?? "";
    this._vaultPath = options.vaultPath ?? null;
  }

  async _prepareContext(options) {
    return {
      npcName: this._npcName,
      history: this._history,
      system: game.settings.get(MODULE_ID, "activeSystem"),
    };
  }

  _onRender(context, options) {
    const $el = $(this.element);
    $el.find("#dialog-send").on("click", () => this._send());
    $el.find("#dialog-input").on("keydown", (e) => {
      if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        this._send();
      }
    });
    $el.find("#dialog-clear").on("click", () => this._clearHistory());
    $el.find("#dialog-save").on("click", () => this._saveToJournal());
    // Scroll log to bottom on render
    const log = this.element.querySelector("#dialog-log");
    if (log) log.scrollTop = log.scrollHeight;
  }

  async _send() {
    const $el = $(this.element);
    const input = $el.find("#dialog-input");
    const text = input.val().trim();
    if (!text) return;

    const npcName = $el.find("#dialog-npc-name").val().trim() || this._npcName || "NPC";
    this._npcName = npcName;
    input.val("").prop("disabled", true);

    this._appendMessage("You", text, "player");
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
      this._appendMessage(npcName, data.response, "npc");
    } catch (e) {
      this._appendMessage("Error", e.message, "error");
    } finally {
      input.prop("disabled", false).focus();
    }
  }

  _appendMessage(from, text, cls = "player") {
    const log = $(this.element).find("#dialog-log");
    log.append(
      `<div class="dialog-msg dialog-msg--${cls}">
        <strong>${from}:</strong> <span>${text}</span>
      </div>`
    );
    log[0].scrollTop = log[0].scrollHeight;
  }

  _clearHistory() {
    this._history = [];
    $(this.element).find("#dialog-log").empty();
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

  static openForActor(actor) {
    const vaultPath = actor.getFlag(MODULE_ID, "vaultPath") ?? null;
    new DialogPanel({ npcName: actor.name, vaultPath }).render(true);
  }

  static register() {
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
