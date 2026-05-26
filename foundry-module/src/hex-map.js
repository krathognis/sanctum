const { ApplicationV2, HandlebarsApplicationMixin } = foundry.applications.api;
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

function _hexTiles(prefix, count) {
  const base = "modules/sanctum/assets/terrain/hex/";
  return Array.from({ length: count }, (_, i) => `${base}${prefix}_tile_${String(i + 1).padStart(2, "0")}.png`);
}

const TERRAIN_TILES = {
  forest:    _hexTiles("nature",  22),
  plains:    _hexTiles("nature",  22),
  hills:     _hexTiles("autumn",  14),
  mountains: _hexTiles("ice",     19),
  swamp:     [..._hexTiles("nature", 22), ..._hexTiles("autumn", 14)],
  desert:    _hexTiles("desert",  20),
  coast:     _hexTiles("water",    7),
  water:     _hexTiles("water",    7),
  ruins:     _hexTiles("lava",    18),
  dungeon:   _hexTiles("lava",    18),
};

function _pickTile(terrain) {
  const pool = TERRAIN_TILES[terrain] ?? TERRAIN_TILES.plains;
  return pool[Math.floor(Math.random() * pool.length)];
}

const DEFAULT_WEIGHTS = {
  forest:    20,
  plains:    25,
  hills:     15,
  mountains: 10,
  swamp:     8,
  desert:    5,
  coast:     5,
  water:     10,
  ruins:     2,
  dungeon:   0,
};

export class HexMapCreator extends HandlebarsApplicationMixin(ApplicationV2) {
  static DEFAULT_OPTIONS = {
    id: "sanctum-hex-creator",
    window: { title: "Sanctum — Create Hex Map Scene" },
    position: { width: 420, height: "auto" },
    classes: ["sanctum-hex-creator"],
  };

  static PARTS = {
    main: { template: `modules/${MODULE_ID}/templates/hex-map.hbs` },
  };

  async _prepareContext(options) {
    return {
      hexLayouts: [
        { value: 2, label: "Pointy-top rows (standard hex crawl)" },
        { value: 3, label: "Flat-top columns" },
      ],
      terrainTypes: TERRAIN_TYPES,
    };
  }

  _onRender(context, options) {
    const form = this.element.querySelector("form");
    if (form) {
      form.addEventListener("submit", (e) => {
        e.preventDefault();
        const fd = new foundry.applications.ux.FormDataExtended(e.target).object;
        this._createScene(fd);
      });
    }
    // Also handle explicit create button click
    $(this.element).find("[data-action=create]").on("click", (e) => {
      e.preventDefault();
      const form = this.element.querySelector("form");
      if (form) form.dispatchEvent(new Event("submit", { cancelable: true }));
    });
  }

  async _createScene(formData) {
    const hexSize = parseInt(formData.hexSize) || 100;
    const terrain  = formData.defaultTerrain || "plains";
    const fillTiles = formData.fillTiles === true || formData.fillTiles === "on";

    const scene = await Scene.create({
      name: formData.name || "Overworld",
      width: parseInt(formData.width) || 4000,
      height: parseInt(formData.height) || 3000,
      grid: {
        type: parseInt(formData.hexLayout),
        size: hexSize,
        color: "#555555",
        alpha: 0.25,
      },
      backgroundColor: formData.bgColor || "#1a2d1a",
      padding: 0.05,
      tokenVision: false,
      environment: {
        globalLight: { enabled: true },
        darknessLevel: 0,
      },
    });

    if (fillTiles) {
      await scene.setFlag(MODULE_ID, "pendingTerrainFill", { terrain, hexSize });
    }

    const campaignId = game.settings.get(MODULE_ID, "campaignId");
    if (campaignId) {
      try {
        const map = await window.Sanctum.fetch("/maps/", {
          method: "POST",
          body: JSON.stringify({
            campaign_id: campaignId,
            scene_name: scene.name,
            hex_type: parseInt(formData.hexLayout),
            hex_size: hexSize,
          }),
        });
        await scene.setFlag(MODULE_ID, "hexMapId", map.id);
      } catch (_) {}
    }

    ui.notifications.info(`Sanctum | Scene "${scene.name}" created — activating…`);
    await scene.view();
    this.close();
  }

  static async _fillTerrainTiles(scene) {
    const pending = scene.getFlag(MODULE_ID, "pendingTerrainFill");
    if (!pending) return;

    const weights = pending.weights ?? { plains: 1 };
    const totalWeight = Object.values(weights).reduce((s, v) => s + v, 0);
    if (totalWeight <= 0) return;

    const grid = canvas.grid;
    const hexSize = scene.grid.size;
    const sceneW = scene.width;
    const sceneH = scene.height;

    // Enumerate every valid hex cell
    const cols = Math.ceil(sceneW / hexSize) + 2;
    const rows = Math.ceil(sceneH / (hexSize * 0.866)) + 2;
    const hexes = [];
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        const { x, y } = grid.getTopLeftPoint({ i: r, j: c });
        if (x < -hexSize || y < -hexSize || x > sceneW + hexSize || y > sceneH + hexSize) continue;
        hexes.push({ x, y, cx: x + hexSize / 2, cy: y + hexSize / 2 });
      }
    }
    if (!hexes.length) return;

    // Scatter Voronoi seeds using weights as seed-count proportions
    const numSeeds = Math.max(8, Math.min(32, Math.floor(hexes.length / 12)));
    const seeds = [];
    for (let i = 0; i < numSeeds; i++) {
      // Weighted random pick
      let r = Math.random() * totalWeight;
      let terrain = Object.keys(weights)[0];
      for (const [t, w] of Object.entries(weights)) {
        r -= w;
        if (r <= 0) { terrain = t; break; }
      }
      seeds.push({ cx: Math.random() * sceneW, cy: Math.random() * sceneH, terrain });
    }

    // Assign each hex the terrain of its nearest seed (Voronoi)
    const fallback = Object.keys(weights)[0];
    const tileData = hexes.map(({ x, y, cx, cy }) => {
      let minD = Infinity, terrain = fallback;
      for (const s of seeds) {
        const d = (cx - s.cx) ** 2 + (cy - s.cy) ** 2;
        if (d < minD) { minD = d; terrain = s.terrain; }
      }
      return {
        texture: { src: _pickTile(terrain) },
        x, y, width: hexSize, height: hexSize,
        z: 0, alpha: 1, hidden: false, locked: true,
      };
    });

    await scene.unsetFlag(MODULE_ID, "pendingTerrainFill");
    await scene.createEmbeddedDocuments("Tile", tileData);
    ui.notifications.info(`Sanctum | Placed ${tileData.length} hex tiles across ${numSeeds} biome regions.`);
  }

  static async _fillCurrentScene(weights) {
    const scene = canvas.scene;
    if (!scene) return;
    if (!scene.grid?.type || scene.grid.type < 2) {
      ui.notifications.warn("Sanctum | Active scene is not a hex grid.");
      return;
    }
    await scene.setFlag(MODULE_ID, "pendingTerrainFill", { weights });
    await HexMapCreator._fillTerrainTiles(scene);
  }

  static register() {
    Hooks.on("renderSceneDirectory", (_app, html) => {
      const $h = $(html);
      if ($h.find(".sanctum-hex-btn").length) return;

      const btn = $(`<button class="sanctum-hex-btn" title="Create Hex Overworld Scene">⬡ Hex Map</button>`);
      btn.click(() => new HexMapCreator().render(true));

      const fillBtn = $(`<button class="sanctum-hex-fill-btn" title="Fill hex tiles on active scene">⬡ Fill Tiles</button>`);
      fillBtn.click(async () => {
        const weightRows = TERRAIN_TYPES.map(t => `
          <label style="align-self:center;padding-right:4px">${t.label}</label>
          <input type="number" name="w_${t.value}" min="0" max="100"
            value="${DEFAULT_WEIGHTS[t.value] ?? 0}"
            style="width:52px;text-align:right">
        `).join("");

        const weights = await foundry.applications.api.DialogV2.wait({
          window: { title: "⬡ Fill Hex Tiles — Terrain Mix" },
          content: `<div style="padding:4px 2px">
            <p style="margin:0 0 8px;font-size:0.82em;color:#999">
              Weights are relative — they're normalized automatically.<br>
              Set to 0 to exclude a terrain type.
            </p>
            <div style="display:grid;grid-template-columns:1fr 56px;gap:3px 6px;align-items:center">
              ${weightRows}
            </div>
          </div>`,
          buttons: [
            {
              action: "ok",
              label: "Fill",
              callback: (_e, btn) => {
                const result = {};
                for (const t of TERRAIN_TYPES) {
                  const v = parseInt(btn.form.elements[`w_${t.value}`]?.value) || 0;
                  if (v > 0) result[t.value] = v;
                }
                return Object.keys(result).length ? result : null;
              },
            },
            { action: "cancel", label: "Cancel", callback: () => null },
          ],
          rejectClose: false,
        }).catch(() => null);

        if (!weights) return;
        ui.notifications.info("Sanctum | Placing hex tiles…");
        await HexMapCreator._fillCurrentScene(weights);
      });

      $h.find(".header-actions").prepend(fillBtn).prepend(btn);
    });

    Hooks.on("canvasReady", (c) => {
      canvas.stage.on("pointerdown", HexMapCreator._onCanvasClick);
      HexMapCreator._fillTerrainTiles(c.scene).catch(err =>
        console.error("Sanctum | _fillTerrainTiles error:", err)
      );
    });
  }

  static async _getCellState(col, row) {
    const hexMapId = canvas.scene?.getFlag(MODULE_ID, "hexMapId");
    if (!hexMapId) return null;
    try {
      return await window.Sanctum.fetch(`/maps/${hexMapId}/cells/${col}/${row}`);
    } catch (_) {
      return null;
    }
  }

  static async _toggleExplored(col, row) {
    const hexMapId = canvas.scene?.getFlag(MODULE_ID, "hexMapId");
    if (!hexMapId) return;
    try {
      const cell = await window.Sanctum.fetch(
        `/maps/${hexMapId}/cells/${col}/${row}/toggle-explore`,
        { method: "POST" }
      );
      ui.notifications.info(`Sanctum | Hex ${col},${row} marked ${cell.explored ? "explored" : "unexplored"}.`);
      return cell;
    } catch (err) {
      ui.notifications.warn(`Sanctum | Could not update hex exploration: ${err.message}`);
    }
  }

  static async _onCanvasClick(event) {
    if (!event.originalEvent?.altKey) return;
    if (!canvas.scene?.grid?.type || canvas.scene.grid.type < 2) return;

    const pos = event.getLocalPosition(canvas.stage);
    const {i: gx, j: gy} = canvas.grid.getOffset({x: pos.x, y: pos.y});
    const hexKey = `${gx},${gy}`;
    const col = gy, row = gx;

    const [results, cell] = await Promise.all([
      window.Sanctum.fetch(`/lore/search?q=hex%3A+${gx}%2C${gy}&folder=Locations`).catch(() => []),
      HexMapCreator._getCellState(col, row),
    ]);

    const exploredHtml = cell != null
      ? `<span style="float:right;${cell.explored ? "color:#6a9a3a;font-weight:bold" : "color:#888"}">${cell.explored ? "✓ Explored" : "○ Unexplored"}</span>`
      : "";

    const exploreBtn = cell != null ? {
      explore: {
        label: cell.explored ? "Mark Unexplored" : "Mark Explored",
        callback: () => HexMapCreator._toggleExplored(col, row),
      },
    } : {};

    if (results.length > 0) {
      const loc = results[0];
      const terrainBadge = cell?.terrain && cell.terrain !== "unknown"
        ? `<span style="color:#aaa"> — ${cell.terrain}</span>`
        : "";
      new Dialog({
        title: `Hex [${hexKey}] — ${loc.metadata?.name ?? loc.path}`,
        content: `
          <p>${exploredHtml}<strong>${loc.path}</strong>${terrainBadge}</p>
          <p style="font-style:italic">${loc.excerpt || "(no excerpt)"}</p>`,
        buttons: {
          ...exploreBtn,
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
      const terrainOptions = TERRAIN_TYPES.map(
        (t) => `<option value="${t.value}">${t.label}</option>`
      ).join("");

      new Dialog({
        title: `New Location — Hex [${hexKey}]`,
        content: `
          <div style="display:grid;gap:6px;padding:4px">
            ${exploredHtml ? `<p style="margin:0">${exploredHtml}</p>` : ""}
            <label>Name</label>
            <input id="hex-loc-name" type="text" placeholder="The Ashwood" />
            <label>Terrain</label>
            <select id="hex-loc-terrain">${terrainOptions}</select>
          </div>`,
        buttons: {
          ...exploreBtn,
          create: {
            label: "Create + AI Expand",
            callback: async (html) => {
              const name = html.find("#hex-loc-name").val().trim() || `Hex ${hexKey}`;
              const terrain = html.find("#hex-loc-terrain").val();
              await window.Sanctum.fetch("/lore/generate", {
                method: "POST",
                body: JSON.stringify({
                  prompt: `Describe the ${terrain} location "${name}" at hex [${hexKey}] for a solo RPG hex crawl.`,
                  path: `Locations/${name}.md`,
                  system: window.Sanctum.system,
                  metadata: { name, type: "location", terrain, hex: hexKey },
                }),
              });
              ui.notifications.info(`Sanctum | "${name}" created (pending review).`);

              const {x: px, y: py} = canvas.grid.getTopLeftPoint({i: gx, j: gy});
              await Note.create({
                x: px + canvas.grid.size / 2,
                y: py + canvas.grid.size / 2,
                label: name,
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
