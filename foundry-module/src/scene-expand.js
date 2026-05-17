export class SceneExpander {
  static register() {
    // Right-click context menu on Actor sidebar
    Hooks.on("getActorDirectoryEntryContext", (_html, options) => {
      options.push({
        name: "Sanctum: Expand NPC",
        icon: "<i class='fas fa-wand-sparkles'></i>",
        condition: (li) => !!li.data("documentId"),
        callback: async (li) => {
          const actor = game.actors.get(li.data("documentId"));
          if (!actor) return;
          SceneExpander._showExpansion(
            `NPC: ${actor.name}`,
            await window.Sanctum.expandNPC(actor.name, actor.type, {
              system: actor.system,
            })
          );
        },
      });
    });

    // Scene Notes context menu
    Hooks.on("getSceneDirectoryEntryContext", (_html, options) => {
      options.push({
        name: "Sanctum: Expand Scene",
        icon: "<i class='fas fa-scroll'></i>",
        condition: () => true,
        callback: async (li) => {
          const scene = game.scenes.get(li.data("documentId"));
          if (!scene) return;
          SceneExpander._showExpansion(
            `Scene: ${scene.name}`,
            await window.Sanctum.expandScene(scene.name, { notes: scene.notes })
          );
        },
      });
    });

    // Macro: expose quick roll helper
    Hooks.once("ready", () => {
      game.macros?.contents
        .filter((m) => m.name.startsWith("Sanctum:"))
        .forEach((m) => console.log(`sanctum | macro registered: ${m.name}`));
    });
  }

  static _showExpansion(title, data) {
    new Dialog({
      title,
      content: `<div class="sanctum-expansion">${data.result ?? data}</div>`,
      buttons: {
        copy: {
          label: "Copy",
          callback: () => navigator.clipboard.writeText(data.result ?? data),
        },
        close: { label: "Close" },
      },
    }).render(true);
  }
}
