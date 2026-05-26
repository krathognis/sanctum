const { ApplicationV2, HandlebarsApplicationMixin } = foundry.applications.api;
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

export class SceneTemplates extends HandlebarsApplicationMixin(ApplicationV2) {
  static DEFAULT_OPTIONS = {
    id: "sanctum-scene-templates",
    window: { title: "Sanctum — Scene Templates" },
    position: { width: 440, height: "auto" },
    classes: ["sanctum-scene-templates"],
  };

  static PARTS = {
    main: { template: `modules/${MODULE_ID}/templates/scene-templates.hbs` },
  };

  async _prepareContext(options) {
    return {
      presets: Object.entries(SCENE_PRESETS).map(([key, p]) => ({ key, ...p })),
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

    // Show description for selected preset
    const select = this.element.querySelector("[name=preset]");
    const updateDesc = () => {
      this.element.querySelectorAll(".preset-desc").forEach(el => {
        el.style.display = el.dataset.preset === select?.value ? "block" : "none";
      });
    };
    select?.addEventListener("change", updateDesc);
    updateDesc();
  }

  async _createScene(formData) {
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
      padding: 0.05,
      environment: {
        globalLight: { enabled: preset.globalLight },
        darknessLevel: preset.darkness,
      },
    });

    ui.notifications.info(`Sanctum | Scene "${name}" created from ${preset.label} template.`);
    await scene.view();
    this.close();

    if (formData.preset === "wilderness" || formData.preset === "overworld") {
      const campaignId = game.settings.get(MODULE_ID, "campaignId");
      if (campaignId) {
        try {
          const map = await window.Sanctum.fetch("/maps/", {
            method: "POST",
            body: JSON.stringify({
              campaign_id: campaignId,
              scene_name: name,
              hex_type: preset.grid.type,
              hex_size: preset.grid.size,
            }),
          });
          await scene.setFlag(MODULE_ID, "hexMapId", map.id);
        } catch (_) {}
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
