const MODULE_ID = "sanctum";

const TERRAIN_TYPES = [
  { value: "forest",     label: "Forest",           color: "#2d5a27" },
  { value: "plains",     label: "Plains",            color: "#8fa832" },
  { value: "hills",      label: "Hills",             color: "#7a6b3d" },
  { value: "mountains",  label: "Mountains",         color: "#6b6b6b" },
  { value: "swamp",      label: "Swamp",             color: "#4a5e3a" },
  { value: "desert",     label: "Desert",            color: "#c4a35a" },
  { value: "coast",      label: "Coast",             color: "#5a8fb8" },
  { value: "water",      label: "Water / Sea",       color: "#2a6090" },
  { value: "ruins",      label: "Ruins",             color: "#8a7060" },
  { value: "dungeon",    label: "Dungeon Entrance",  color: "#3a2a2a" },
];

export class HexMapCreator extends FormApplication {
  static get defaultOptions() {
    return foundry.utils.mergeObject(super.defaultOptions, {
      id: "sanctum-hex-creator",
      title: "Sanctum — Create Hex Map Scene",
      template: `modules/${MODULE_ID}/templates/hex-map.hbs`,
      width: 420,
      height: "auto",
      classes: ["sanctum-hex-creator"],
    });
  }

  getData() {
    return {
      hexLayouts: [
        { value: 2, label: "Pointy-top rows (standard hex crawl)" },
        { value: 3, label: "Flat-top columns" },
      ],
      terrainTypes: TERRAIN_TYPES,
    };
  }

  async _updateObject(_event, formData) {
    const scene = await Scene.create({
      name: formData.name || "Overworld",
      width: parseInt(formData.width) || 4000,
      height: parseInt(formData.height) || 3000,
      grid: {
        type: parseInt(formData.hexLayout),
        size: parseInt(formData.hexSize) || 100,
        color: "#555555",
        alpha: 0.25,
      },
      backgroundColor: formData.bgColor || "#1a2d1a",
      padding: 0.05,
      tokenVision: false,
    });

    ui.notifications.info(`Sanctum | Scene "${scene.name}" created.`);
    await scene.view();
  }

  static register() {
    Hooks.on("renderSceneDirectory", (_app, html) => {
      const btn = $(`<button class="sanctum-hex-btn" title="Create Hex Overworld Scene">⬡ Hex Map</button>`);
      btn.click(() => new HexMapCreator().render(true));
      $(html).find(".header-actions").prepend(btn);
    });

    // Alt+click on canvas: look up or create vault location for that hex
    Hooks.on("canvasReady", () => {
      canvas.app.renderer.plugins.interaction.on("pointerdown", HexMapCreator._onCanvasClick);
    });
  }

  static async _onCanvasClick(event) {
    if (!event.data?.originalEvent?.altKey) return;
    if (!canvas.scene?.grid?.type || canvas.scene.grid.type < 2) return; // non-hex scene

    const pos = event.data.getLocalPosition(canvas.stage);
    const [gx, gy] = canvas.grid.getGridPositionFromPixels(pos.x, pos.y);
    const hexKey = `${gx},${gy}`;

    let results = [];
    try {
      results = await window.Sanctum.fetch(`/lore/search?q=hex%3A+${gx}%2C${gy}&folder=Locations`);
    } catch (_) {}

    if (results.length > 0) {
      const loc = results[0];
      new Dialog({
        title: `Hex [${hexKey}] — ${loc.metadata?.name ?? loc.path}`,
        content: `
          <p><strong>${loc.path}</strong></p>
          <p style="font-style:italic">${loc.excerpt || "(no excerpt)"}</p>`,
        buttons: {
          expand: {
            label: "AI Expand",
            callback: async () => {
              const r = await window.Sanctum.expandLocation(
                loc.metadata?.name ?? loc.path,
                loc.metadata?.terrain ?? "wilderness",
                { hex: hexKey }
              );
              new Dialog({
                title: "Expanded",
                content: `<p>${r.result}</p>`,
                buttons: { close: { label: "Close" } },
              }).render(true);
            },
          },
          obsidian: {
            label: "Open in Obsidian",
            callback: () =>
              window.open(
                `obsidian://open?vault=Sanctum&file=${encodeURIComponent(loc.path.replace(".md", ""))}`
              ),
          },
          close: { label: "Close" },
        },
      }).render(true);
    } else {
      // No existing note — offer to create one
      const terrainOptions = TERRAIN_TYPES.map(
        (t) => `<option value="${t.value}">${t.label}</option>`
      ).join("");

      new Dialog({
        title: `New Location — Hex [${hexKey}]`,
        content: `
          <div style="display:grid;gap:6px;padding:4px">
            <label>Name</label>
            <input id="hex-loc-name" type="text" placeholder="The Ashwood" />
            <label>Terrain</label>
            <select id="hex-loc-terrain">${terrainOptions}</select>
          </div>`,
        buttons: {
          create: {
            label: "Create + AI Expand",
            callback: async (html) => {
              const name = html.find("#hex-loc-name").val().trim() || `Hex ${hexKey}`;
              const terrain = html.find("#hex-loc-terrain").val();
              const r = await window.Sanctum.fetch("/lore/generate", {
                method: "POST",
                body: JSON.stringify({
                  prompt: `Describe the ${terrain} location "${name}" at hex [${hexKey}] for a solo RPG hex crawl.`,
                  path: `Locations/${name}.md`,
                  system: window.Sanctum.system,
                  metadata: { name, type: "location", terrain, hex: hexKey },
                }),
              });
              ui.notifications.info(`Sanctum | "${name}" created (pending review).`);

              // Drop a map Note pin on this hex
              const [px, py] = canvas.grid.getPixelsFromGridPosition(gx, gy);
              await Note.create({
                x: px + canvas.grid.size / 2,
                y: py + canvas.grid.size / 2,
                text: name,
                fontSize: 20,
                textAnchor: 1,
              });
            },
          },
          cancel: { label: "Cancel" },
        },
      }).render(true);
    }
  }
}
