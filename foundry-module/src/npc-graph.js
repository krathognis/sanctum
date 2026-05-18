const MODULE_ID = "sanctum";

const TYPE_COLORS = {
  ally:     "#2a7a2a",
  enemy:    "#c00",
  family:   "#7a5500",
  employer: "#225588",
  rival:    "#884422",
  contact:  "#558822",
  neutral:  "#666",
  unknown:  "#aaa",
};

export class NPCGraph extends Application {
  static get defaultOptions() {
    return foundry.utils.mergeObject(super.defaultOptions, {
      id: "sanctum-npc-graph",
      title: "Sanctum — NPC Relationships",
      template: `modules/${MODULE_ID}/templates/npc-graph.hbs`,
      width: 620,
      height: 680,
      resizable: true,
      classes: ["sanctum-npc-graph"],
    });
  }

  constructor(options = {}) {
    super(options);
    this._campaignId = options.campaignId ?? null;
  }

  async getData() {
    if (!this._campaignId) {
      const campaigns = await window.Sanctum.fetch("/campaigns");
      return { campaigns, relationships: [], nodes: [], campaignId: null };
    }
    try {
      const rels = await window.Sanctum.fetch(`/relationships/campaign/${this._campaignId}`);
      const npcs = await window.Sanctum.fetch("/lore/npcs");
      // Build unique node list from vault NPC paths
      const nodeSet = new Set();
      rels.forEach(r => { nodeSet.add(r.from_path); nodeSet.add(r.to_path); });
      const nodes = Array.from(nodeSet).map(p => ({
        path: p,
        label: p.split("/").pop().replace(/\.md$/, ""),
        known: npcs.includes(p),
      }));
      return { relationships: rels, nodes, campaignId: this._campaignId, campaigns: [] };
    } catch (e) {
      return { relationships: [], nodes: [], campaignId: this._campaignId, campaigns: [], error: e.message };
    }
  }

  activateListeners(html) {
    super.activateListeners(html);
    html.find("#npc-graph-campaign-select").change((e) => {
      this._campaignId = e.target.value || null;
      this.render();
    });
    html.find(".rel-add-btn").click(() => this._addRelationship(html));
    html.find(".rel-delete-btn").click((e) => this._deleteRel(e.currentTarget.dataset.id));
    // Draw graph after render
    this._drawGraph(html);
  }

  _drawGraph(html) {
    const canvas = html.find("#npc-graph-canvas")[0];
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    const rels = JSON.parse(canvas.dataset.rels || "[]");
    const nodes = JSON.parse(canvas.dataset.nodes || "[]");
    if (!nodes.length) return;

    const W = canvas.width = canvas.offsetWidth || 580;
    const H = canvas.height = 280;
    ctx.clearRect(0, 0, W, H);

    // Simple circular layout
    const positions = {};
    nodes.forEach((n, i) => {
      const angle = (2 * Math.PI * i) / nodes.length - Math.PI / 2;
      const rx = (W / 2 - 60), ry = (H / 2 - 40);
      positions[n.path] = {
        x: W / 2 + rx * Math.cos(angle),
        y: H / 2 + ry * Math.sin(angle),
        label: n.label,
      };
    });

    // Draw edges
    rels.forEach(r => {
      const a = positions[r.from_path], b = positions[r.to_path];
      if (!a || !b) return;
      ctx.beginPath();
      ctx.moveTo(a.x, a.y);
      ctx.lineTo(b.x, b.y);
      ctx.strokeStyle = TYPE_COLORS[r.relationship_type] || "#888";
      ctx.lineWidth = 1 + Math.abs(r.strength);
      ctx.globalAlpha = 0.7;
      ctx.stroke();
      ctx.globalAlpha = 1;
      // Label edge at midpoint
      const mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2;
      ctx.font = "10px sans-serif";
      ctx.fillStyle = TYPE_COLORS[r.relationship_type] || "#888";
      ctx.textAlign = "center";
      ctx.fillText(r.relationship_type, mx, my - 4);
    });

    // Draw nodes
    Object.entries(positions).forEach(([, pos]) => {
      ctx.beginPath();
      ctx.arc(pos.x, pos.y, 18, 0, 2 * Math.PI);
      ctx.fillStyle = "#f9f5ef";
      ctx.strokeStyle = "#4a3a28";
      ctx.lineWidth = 1.5;
      ctx.fill();
      ctx.stroke();
      ctx.font = "bold 10px sans-serif";
      ctx.fillStyle = "#222";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      const label = pos.label.length > 10 ? pos.label.slice(0, 9) + "…" : pos.label;
      ctx.fillText(label, pos.x, pos.y);
    });
  }

  async _addRelationship(html) {
    const npcs = await window.Sanctum.fetch("/lore/npcs");
    const options = npcs.map(p => `<option value="${p}">${p.split("/").pop().replace(/\.md$/, "")}</option>`).join("");
    const typeOptions = ["ally", "enemy", "neutral", "family", "employer", "rival", "contact", "unknown"]
      .map(t => `<option value="${t}">${t}</option>`).join("");

    new Dialog({
      title: "Add NPC Relationship",
      content: `
        <div style="display:grid;gap:6px;padding:4px">
          <label>From NPC <select id="rel-from">${options}</select></label>
          <label>To NPC <select id="rel-to">${options}</select></label>
          <label>Type <select id="rel-type">${typeOptions}</select></label>
          <label>Strength (-3 to +3) <input id="rel-strength" type="number" min="-3" max="3" value="0" /></label>
          <label>Notes <input id="rel-notes" type="text" style="width:100%" /></label>
        </div>`,
      buttons: {
        save: {
          label: "Add",
          callback: async (dlg) => {
            await window.Sanctum.fetch("/relationships/", {
              method: "POST",
              body: JSON.stringify({
                campaign_id: this._campaignId,
                from_path: dlg.find("#rel-from").val(),
                to_path: dlg.find("#rel-to").val(),
                relationship_type: dlg.find("#rel-type").val(),
                strength: parseInt(dlg.find("#rel-strength").val()) || 0,
                notes: dlg.find("#rel-notes").val(),
              }),
            });
            this.render();
          },
        },
        cancel: { label: "Cancel" },
      },
    }).render(true);
  }

  async _deleteRel(id) {
    if (!confirm("Remove this relationship?")) return;
    await window.Sanctum.fetch(`/relationships/${id}`, { method: "DELETE" });
    this.render();
  }

  static register() {
    Hooks.on("renderActorDirectory", (_app, html) => {
      const btn = $(`<button class="sanctum-graph-btn" title="NPC Relationships">⬡ Relations</button>`);
      btn.click(() => new NPCGraph().render(true));
      $(html).find(".header-actions").prepend(btn);
    });
  }
}
