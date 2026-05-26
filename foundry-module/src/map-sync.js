const MODULE_ID = "sanctum";

export class MapSync {
  /**
   * Push all Note pins on the current scene to the Obsidian vault as Location stubs.
   * Skips any that already exist in the vault.
   */
  static async pushNotesToVault() {
    if (!canvas.scene) return ui.notifications.warn("No active scene.");

    const notes = canvas.scene.notes.contents;
    if (!notes.length) return ui.notifications.info("No map notes on this scene.");

    let created = 0, skipped = 0;

    for (const note of notes) {
      const name = note.label || note.text || `Note ${note.id}`;
      const path = `Locations/${name}.md`;

      // Check if vault note already exists
      try {
        await window.Sanctum.fetch(`/lore/notes/${path}`);
        skipped++;
        continue;
      } catch (_) {}

      // Create stub in vault
      await window.Sanctum.fetch(`/lore/notes/${path}`, {
        method: "PUT",
        body: JSON.stringify({
          path,
          content: `_Stub created from Foundry map pin. Expand with AI or manually._`,
          metadata: {
            name,
            type: "location",
            scene: canvas.scene.name,
            x: note.x,
            y: note.y,
            ai_generated: false,
            pending_review: false,
          },
        }),
      });
      created++;
    }

    ui.notifications.info(`Sanctum | Vault sync: ${created} created, ${skipped} already existed.`);
  }

  /**
   * Pull all Locations from the vault that have matching scene/hex metadata
   * and drop Note pins on the current scene for any that don't already have one.
   */
  static async pullVaultToMap() {
    if (!canvas.scene) return ui.notifications.warn("No active scene.");

    const locations = await window.Sanctum.fetch("/lore/locations");
    const existingNames = new Set(canvas.scene.notes.contents.map((n) => n.label));

    let placed = 0;
    for (const locPath of locations) {
      const note = await window.Sanctum.fetch(`/lore/notes/${locPath}`);
      const name = note.metadata?.name ?? locPath.replace(/^Locations\//, "").replace(".md", "");
      if (existingNames.has(name)) continue;

      // Place at stored coords if available, otherwise random placement
      const x = note.metadata?.x ?? Math.floor(Math.random() * (canvas.scene.width - 200) + 100);
      const y = note.metadata?.y ?? Math.floor(Math.random() * (canvas.scene.height - 200) + 100);

      await Note.create({ x, y, label: name, fontSize: 18, textAnchor: 1 });
      placed++;
    }

    ui.notifications.info(`Sanctum | Pulled ${placed} vault locations onto map.`);
  }

  static register() {
    // Add sync controls to Scene controls toolbar
    // v13: controls is an object keyed by name; tools is also an object keyed by name
    Hooks.on("getSceneControlButtons", (controls) => {
      const notes = Array.isArray(controls)
        ? controls.find((c) => c.name === "notes")
        : controls["notes"];
      if (!notes) return;

      const toolEntry = (name, title, icon, onClick) => ({ name, title, icon, button: true, onClick });

      if (Array.isArray(notes.tools)) {
        notes.tools.push(
          toolEntry("sanctum-push", "Sanctum: Push map pins → Vault", "fas fa-upload", () => MapSync.pushNotesToVault()),
          toolEntry("sanctum-pull", "Sanctum: Pull vault locations → Map", "fas fa-download", () => MapSync.pullVaultToMap())
        );
      } else {
        notes.tools["sanctum-push"] = toolEntry("sanctum-push", "Sanctum: Push map pins → Vault", "fas fa-upload", () => MapSync.pushNotesToVault());
        notes.tools["sanctum-pull"] = toolEntry("sanctum-pull", "Sanctum: Pull vault locations → Map", "fas fa-download", () => MapSync.pullVaultToMap());
      }
    });
  }
}
