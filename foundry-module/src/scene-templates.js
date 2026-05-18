const MODULE_ID = "sanctum";

const SCENE_PRESETS = {
  dungeon: {
    label: "Dungeon / Delve",
    width: 2800,
    height: 2000,
    grid: { type: 1, size: 70, color: "#444444", alpha: 0.3 },
    backgroundColor: "#0d0d0d",
    tokenVision: true,
    globalLight: false,
    darkness: 1.0,
    description: "Dark grid dungeon — no ambient light, full fog of war.",
  },
  settlement: {
    label: "Settlement / Town",
    width: 3000,
    height: 2400,
    grid: { type: 1, size: 70, color: "#888888", alpha: 0.15 },
    backgroundColor: "#2a2010",
    tokenVision: false,
    globalLight: true,
    darkness: 0.0,
    description: "Lit town map — ambient daylight, no fog.",
  },
  battle: {
    label: "Battle Map",
    width: 1400,
    height: 1400,
    grid: { type: 1, size: 100, color: "#666666", alpha: 0.4 },
    backgroundColor: "#1a1a10",
    tokenVision: true,
    globalLight: false,
    darkness: 0.5,
    description: "Tactical combat — medium darkness, token vision.",
  },
  wilderness: {
    label: "Wilderness / Region",
    width: 4000,
    height: 3000,
    grid: { type: 2, size: 100, color: "#555555", alpha: 0.2 },
    backgroundColor: "#1a2d1a",
    tokenVision: false,
    globalLight: true,
    darkness: 0.0,
    description: "Hex wilderness — ambient daylight for overland travel.",
  },
};

export class SceneTemplates extends FormApplication {
  static get defaultOptions() {
    return foundry.utils.mergeObject(super.defaultOptions, {
      id: "sanctum-scene-templates",
      title: "Sanctum — Scene Templates",
      template: `modules/${MODULE_ID}/templates/scene-templates.hbs`,
      width: 440,
      height: "auto",
      classes: ["sanctum-scene-templates"],
    });
  }

  getData() {
    return {
      presets: Object.entries(SCENE_PRESETS).map(([key, p]) => ({ key, ...p })),
    };
  }

  async _updateObject(_event, formData) {
    const preset = SCENE_PRESETS[formData.preset];
    if (!preset) return;

    const name = formData.name?.trim() || preset.label;

    const scene = await Scene.create({
      name,
      width: preset.width,
      height: preset.height,
      grid: preset.grid,
      backgroundColor: preset.backgroundColor,
      tokenVision: preset.tokenVision,
      globalLight: preset.globalLight,
      darkness: preset.darkness,
      padding: 0.05,
    });

    ui.notifications.info(`Sanctum | Scene "${name}" created from ${preset.label} template.`);
    await scene.view();

    // Register hex map in backend if it's a wilderness scene
    if (formData.preset === "wilderness" || formData.preset === "overworld") {
      const campaignId = game.settings.get(MODULE_ID, "campaignId");
      if (campaignId) {
        await window.Sanctum.fetch("/maps/", {
          method: "POST",
          body: JSON.stringify({
            campaign_id: campaignId,
            scene_name: name,
            hex_type: preset.grid.type,
            hex_size: preset.grid.size,
          }),
        }).catch(() => {}); // non-fatal if backend not reachable
      }
    }
  }

  static register() {
    Hooks.on("renderSceneDirectory", (_app, html) => {
      const btn = $(`<button class="sanctum-scene-btn" title="Sanctum Scene Templates">⚙ Templates</button>`);
      btn.click(() => new SceneTemplates().render(true));
      $(html).find(".header-actions").prepend(btn);
    });
  }
}
