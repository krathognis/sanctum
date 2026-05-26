const { ApplicationV2, HandlebarsApplicationMixin } = foundry.applications.api;
const MODULE_ID = "sanctum";

export class DungeonManager extends HandlebarsApplicationMixin(ApplicationV2) {
  static DEFAULT_OPTIONS = {
    id: "sanctum-dungeon-manager",
    window: { title: "Sanctum — Dungeon Manager", resizable: true },
    position: { width: 560, height: 700 },
    classes: ["sanctum-dungeon-manager"],
  };

  static PARTS = {
    main: { template: `modules/${MODULE_ID}/templates/dungeon-manager.hbs` },
  };

  constructor(options = {}) {
    super(options);
    this._campaignId = options.campaignId ?? game.settings.get(MODULE_ID, "campaignId") ?? null;
    this._dungeonId = null;
    this._dungeon = null;
    this._dungeons = [];
  }

  async _prepareContext(options) {
    if (!this._campaignId) {
      try {
        const campaigns = await window.Sanctum.fetch("/campaigns");
        return { campaigns, campaignId: null, dungeons: [], dungeon: null };
      } catch (e) {
        return { campaigns: [], campaignId: null, dungeons: [], dungeon: null, error: e.message };
      }
    }

    try {
      this._dungeons = await window.Sanctum.fetch(`/dungeon/campaign/${this._campaignId}`);
    } catch (e) {
      return { campaignId: this._campaignId, dungeons: [], dungeon: null, error: e.message };
    }

    if (this._dungeonId) {
      try {
        this._dungeon = await window.Sanctum.fetch(`/dungeon/${this._dungeonId}`);
      } catch (_) {
        this._dungeon = null;
        this._dungeonId = null;
      }
    }

    const dungeons = this._dungeons.map(d => ({ ...d, selected: d.id === this._dungeonId }));
    return {
      campaignId: this._campaignId,
      dungeons,
      dungeon: this._dungeon,
    };
  }

  _onRender(context, options) {
    const $el = $(this.element);

    $el.find("#dm-campaign-select").on("change", (e) => {
      this._campaignId = e.target.value || null;
      this._dungeonId = null;
      this.render();
    });

    $el.find("#dm-dungeon-select").on("change", (e) => {
      this._dungeonId = e.target.value || null;
      this.render();
    });

    $el.find("#dm-new-btn").on("click", () => this._createDungeon());
    $el.find("#dm-generate-btn").on("click", () => this._generateRooms());
    $el.find("#dm-stock-btn").on("click", () => this._stockAll());
    $el.find("#dm-scene-btn").on("click", () => this._generateScene());
    $el.find("#dm-delete-btn").on("click", () => this._deleteDungeon());

    $el.find(".dm-explore-btn").on("click", (e) => {
      const roomId = $(e.currentTarget).closest(".dm-room").data("room-id");
      this._toggleExplored(roomId);
    });

    $el.find(".dm-reveal-btn").on("click", (e) => {
      const roomId = $(e.currentTarget).closest(".dm-room").data("room-id");
      this._toggleRevealed(roomId);
    });

    $el.find(".dm-room-expand-btn").on("click", (e) => {
      const roomId = $(e.currentTarget).closest(".dm-room").data("room-id");
      $el.find(`#dm-room-detail-${roomId}`).toggleClass("hidden");
    });

    $el.find(".dm-save-notes-btn").on("click", (e) => {
      const roomId = $(e.currentTarget).data("room-id");
      const notes = $el.find(`.dm-room-notes[data-room-id="${roomId}"]`).val();
      this._saveNotes(roomId, notes);
    });
  }

  async _createDungeon() {
    const name = await this._prompt("Dungeon name:");
    if (!name) return;

    const typeOpts = ["cave", "ruin", "tomb", "tower", "keep"]
      .map(t => `<option value="${t}">${t}</option>`).join("");

    const config = await this._promptDialog(`
      <div style="display:grid;gap:6px;padding:4px">
        <label>Type <select name="dm-type">${typeOpts}</select></label>
        <label>Min Level <input name="dm-lvl-min" type="number" min="1" max="10" value="1" style="width:60px"></label>
        <label>Max Level <input name="dm-lvl-max" type="number" min="1" max="15" value="3" style="width:60px"></label>
      </div>`, "Configure");
    if (!config) return;

    try {
      const d = await window.Sanctum.fetch("/dungeon/", {
        method: "POST",
        body: JSON.stringify({
          campaign_id: this._campaignId,
          name,
          dungeon_type: config.type,
          level_range_min: parseInt(config.lvlMin) || 1,
          level_range_max: parseInt(config.lvlMax) || 3,
        }),
      });
      this._dungeonId = d.id;
      this.render();
    } catch (e) {
      ui.notifications.error(`Sanctum | ${e.message}`);
    }
  }

  async _generateRooms() {
    if (!this._dungeonId) return;
    const count = parseInt($(this.element).find("#dm-room-count").val()) || 8;
    try {
      await window.Sanctum.fetch(`/dungeon/${this._dungeonId}/generate-rooms`, {
        method: "POST",
        body: JSON.stringify({ room_count: count }),
      });
      ui.notifications.info(`Sanctum | Generated ${count} rooms.`);
      this.render();
    } catch (e) {
      ui.notifications.error(`Sanctum | ${e.message}`);
    }
  }

  async _stockAll() {
    if (!this._dungeonId) return;
    try {
      const result = await window.Sanctum.fetch(`/dungeon/${this._dungeonId}/stock`, { method: "POST" });
      ui.notifications.info(`Sanctum | Stocked ${result.stocked} rooms.`);
      this.render();
    } catch (e) {
      ui.notifications.error(`Sanctum | ${e.message}`);
    }
  }

  async _deleteDungeon() {
    if (!this._dungeonId) return;
    if (!confirm("Delete this dungeon and all its rooms?")) return;
    try {
      await window.Sanctum.fetch(`/dungeon/${this._dungeonId}`, { method: "DELETE" });
      this._dungeonId = null;
      this._dungeon = null;
      this.render();
    } catch (e) {
      ui.notifications.error(`Sanctum | ${e.message}`);
    }
  }

  async _toggleExplored(roomId) {
    try {
      await window.Sanctum.fetch(`/dungeon/${this._dungeonId}/rooms/${roomId}/toggle-explored`, { method: "POST" });
      this.render();
    } catch (e) {
      ui.notifications.error(`Sanctum | ${e.message}`);
    }
  }

  async _toggleRevealed(roomId) {
    try {
      await window.Sanctum.fetch(`/dungeon/${this._dungeonId}/rooms/${roomId}/toggle-revealed`, { method: "POST" });
      this.render();
    } catch (e) {
      ui.notifications.error(`Sanctum | ${e.message}`);
    }
  }

  async _saveNotes(roomId, notes) {
    try {
      await window.Sanctum.fetch(`/dungeon/${this._dungeonId}/rooms/${roomId}`, {
        method: "PATCH",
        body: JSON.stringify({ notes }),
      });
      ui.notifications.info("Sanctum | Notes saved.");
    } catch (e) {
      ui.notifications.error(`Sanctum | ${e.message}`);
    }
  }

  async _generateScene() {
    if (!this._dungeon?.rooms?.length) {
      ui.notifications.warn("Sanctum | Generate rooms first.");
      return;
    }

    const GRID        = 70;
    const FT          = GRID / 5;
    const PAD         = GRID * 4;
    const DOOR_W      = GRID;
    const FLOOR_COLOR = "#252525";

    // ── BFS layout: assign each room a grid slot ──
    const rooms = this._dungeon.rooms;
    const byNum = {};
    rooms.forEach(r => (byNum[r.room_number] = r));

    const pos = {};
    const placed = new Set();
    const queue = [rooms[0].room_number];
    pos[rooms[0].room_number] = { gx: 0, gy: 0 };
    placed.add(rooms[0].room_number);
    const DIR4 = [{ dx: 1, dy: 0 }, { dx: -1, dy: 0 }, { dx: 0, dy: 1 }, { dx: 0, dy: -1 }];

    while (queue.length) {
      const n = queue.shift();
      const room = byNum[n];
      if (!room) continue;
      for (const conn of room.connections) {
        if (placed.has(conn)) continue;
        let ok = false;
        for (const { dx, dy } of DIR4) {
          const nx = pos[n].gx + dx, ny = pos[n].gy + dy;
          if (!Object.values(pos).some(p => p.gx === nx && p.gy === ny)) {
            pos[conn] = { gx: nx, gy: ny };
            placed.add(conn); queue.push(conn); ok = true; break;
          }
        }
        if (!ok) {
          outer: for (let gx = -15; gx < 20; gx++) {
            for (let gy = -15; gy < 20; gy++) {
              if (!Object.values(pos).some(p => p.gx === gx && p.gy === gy)) {
                pos[conn] = { gx, gy }; placed.add(conn); queue.push(conn); break outer;
              }
            }
          }
        }
      }
    }
    let fg = 0, fgy = -8;
    for (const r of rooms) {
      if (!pos[r.room_number]) {
        while (Object.values(pos).some(p => p.gx === fg && p.gy === fgy)) fg++;
        pos[r.room_number] = { gx: fg, gy: fgy };
      }
    }

    // ── Grid slots → pixel rects (snap to GRID) ──
    const maxRoomPx = rooms.reduce((m, r) => Math.max(m, r.width_ft * FT, r.length_ft * FT), 0);
    const slotSize  = Math.round(maxRoomPx / GRID) * GRID + PAD * 2;

    const pxPos = {};
    let minX = Infinity, minY = Infinity;
    rooms.forEach(r => {
      const { gx, gy } = pos[r.room_number] ?? { gx: 0, gy: 0 };
      const w = Math.max(GRID, Math.round((r.width_ft  * FT) / GRID) * GRID);
      const h = Math.max(GRID, Math.round((r.length_ft * FT) / GRID) * GRID);
      const cx = gx * slotSize, cy = gy * slotSize;
      pxPos[r.room_number] = { x: cx - w / 2, y: cy - h / 2, w, h, cx, cy };
      minX = Math.min(minX, cx - w / 2);
      minY = Math.min(minY, cy - h / 2);
    });

    const offX = PAD - minX, offY = PAD - minY;
    rooms.forEach(r => {
      pxPos[r.room_number].x  += offX; pxPos[r.room_number].y  += offY;
      pxPos[r.room_number].cx += offX; pxPos[r.room_number].cy += offY;
    });

    const sceneW = Math.max(...rooms.map(r => pxPos[r.room_number].x + pxPos[r.room_number].w)) + PAD;
    const sceneH = Math.max(...rooms.map(r => pxPos[r.room_number].y + pxPos[r.room_number].h)) + PAD;

    // ── Wall segment helper: split a wall line with GRID-wide door gaps ──
    const segWall = (isVert, fixed, start, end, doorCenters) => {
      const gaps = doorCenters
        .map(c => [c - DOOR_W / 2, c + DOOR_W / 2])
        .filter(([s, e]) => s >= start && e <= end)
        .sort((a, b) => a[0] - b[0]);
      const segs = [];
      let cur = start;
      for (const [gs, ge] of gaps) {
        if (gs > cur) segs.push({ s: cur, e: gs, door: false });
        segs.push({ s: gs, e: ge, door: true });
        cur = ge;
      }
      if (cur < end) segs.push({ s: cur, e: end, door: false });
      return segs.map(({ s, e, door }) => {
        const c = isVert ? [fixed, s, fixed, e] : [s, fixed, e, fixed];
        return door
          ? { c, move: 1, sense: 1, sound: 1, door: 1, ds: 0 }
          : { c, move: 1, sense: 1, sound: 1 };
      });
    };

    // ── Single pass: floor rects + door position collection ──
    const roomDoors = {};
    rooms.forEach(r => { roomDoors[r.room_number] = { top: [], bottom: [], left: [], right: [] }; });

    const floorDrawings = [];
    for (const room of rooms) {
      const { x, y, w, h } = pxPos[room.room_number];
      floorDrawings.push({ type: "r", x, y, width: w, height: h,
        fillType: 1, fillColor: FLOOR_COLOR, fillAlpha: 1,
        strokeWidth: 0, strokeAlpha: 0, z: 0, locked: true });
    }

    const corridorSeen = new Set();
    for (const room of rooms) {
      const pa = pxPos[room.room_number];
      const ax = pa.cx, ay = pa.cy;
      for (const conn of room.connections) {
        const ek = [Math.min(room.room_number, conn), Math.max(room.room_number, conn)].join("-");
        if (corridorSeen.has(ek) || !pxPos[conn]) continue;
        corridorSeen.add(ek);

        const pb = pxPos[conn];
        const bx = pb.cx, by = pb.cy;

        // Door exit from A (L-corridor: horizontal first, then vertical)
        if      (bx > ax) roomDoors[room.room_number].right.push(ay);
        else if (bx < ax) roomDoors[room.room_number].left.push(ay);
        else if (by > ay) roomDoors[room.room_number].bottom.push(bx);
        else if (by < ay) roomDoors[room.room_number].top.push(bx);

        // Door entry into B
        if (bx !== ax) {
          if      (ay < by) roomDoors[conn].top.push(bx);
          else if (ay > by) roomDoors[conn].bottom.push(bx);
          else if (bx > ax) roomDoors[conn].left.push(ay);
          else              roomDoors[conn].right.push(ay);
        } else {
          if (by > ay) roomDoors[conn].top.push(bx);
          else         roomDoors[conn].bottom.push(bx);
        }

        // Horizontal corridor leg
        if (ax !== bx) {
          floorDrawings.push({ type: "r",
            x: Math.min(ax, bx), y: ay - GRID / 2,
            width: Math.abs(bx - ax), height: GRID,
            fillType: 1, fillColor: FLOOR_COLOR, fillAlpha: 1,
            strokeWidth: 0, strokeAlpha: 0, z: 0, locked: true });
        }
        // Vertical corridor leg
        if (ay !== by) {
          floorDrawings.push({ type: "r",
            x: bx - GRID / 2, y: Math.min(ay, by),
            width: GRID, height: Math.abs(by - ay),
            fillType: 1, fillColor: FLOOR_COLOR, fillAlpha: 1,
            strokeWidth: 0, strokeAlpha: 0, z: 0, locked: true });
        }
      }
    }

    // ── Wall documents for all room perimeters ──
    const wallData = [];
    for (const room of rooms) {
      const { x, y, w, h } = pxPos[room.room_number];
      const d = roomDoors[room.room_number];
      wallData.push(...segWall(false, y,     x,     x + w, d.top));
      wallData.push(...segWall(false, y + h, x,     x + w, d.bottom));
      wallData.push(...segWall(true,  x,     y,     y + h, d.left));
      wallData.push(...segWall(true,  x + w, y,     y + h, d.right));
    }

    // ── AmbientLight for lit/dim rooms + entry room torch ──
    const lightData = [];
    const entryNum = rooms[0].room_number;
    for (const room of rooms) {
      const { cx, cy, w, h } = pxPos[room.room_number];
      const isEntry = room.room_number === entryNum;
      const lit = isEntry || room.light === "lit" || room.light === "torch" || room.light === "magic";
      const dim = room.light === "dim";
      if (!lit && !dim) continue;
      const radius = Math.min(w, h) / 2;
      lightData.push({ x: cx, y: cy,
        config: {
          bright: lit ? radius : 0,
          dim: lit ? radius * 1.5 : radius,
          color: lit ? "#ff9933" : "#5566aa",
          luminosity: 0.5,
        },
      });
    }

    // ── GM-only room number labels ──
    const labelData = rooms.map(r => ({
      type: "t",
      x: pxPos[r.room_number].cx - GRID,
      y: pxPos[r.room_number].cy - GRID * 0.6,
      width: GRID * 2, height: GRID,
      text: String(r.room_number),
      fontFamily: "Signika",
      fontSize: 22,
      textColor: "#ffdd88",
      textAlpha: 1,
      fillType: 0,
      strokeWidth: 0,
      locked: true,
      hidden: true,
    }));

    // ── Create scene ──
    const scene = await Scene.create({
      name: `${this._dungeon.name} — Map`,
      width: sceneW, height: sceneH,
      grid: { type: 1, size: GRID, color: "#333333", alpha: 0.15 },
      backgroundColor: "#080808",
      tokenVision: true,
      fogExploration: true,
      padding: 0.05,
      environment: { globalLight: { enabled: false }, darknessLevel: 1.0 },
    });

    await scene.createEmbeddedDocuments("Drawing", floorDrawings);
    await scene.createEmbeddedDocuments("Wall", wallData);
    if (lightData.length) await scene.createEmbeddedDocuments("AmbientLight", lightData);
    await scene.createEmbeddedDocuments("Drawing", labelData);

    ui.notifications.info(`Sanctum | Dungeon map: ${rooms.length} rooms, ${wallData.length} wall segments.`);
    await scene.view();
  }

  _prompt(message) {
    return foundry.applications.api.DialogV2.prompt({
      window: { title: "Sanctum" },
      content: `<p>${message}</p><input name="value" type="text" autofocus style="width:100%" />`,
      ok: { label: "OK", callback: (_event, button) => button.form.elements.value.value.trim() },
      rejectClose: false,
    }).catch(() => null);
  }

  _promptDialog(content, confirmLabel = "OK") {
    return foundry.applications.api.DialogV2.wait({
      window: { title: "Sanctum" },
      content,
      buttons: [
        {
          action: "ok",
          label: confirmLabel,
          callback: (_event, button) => ({
            type:   button.form.elements["dm-type"]?.value,
            lvlMin: button.form.elements["dm-lvl-min"]?.value,
            lvlMax: button.form.elements["dm-lvl-max"]?.value,
          }),
        },
        { action: "cancel", label: "Cancel", callback: () => null },
      ],
      rejectClose: false,
    }).catch(() => null);
  }

  static register() {
    Hooks.on("renderSceneDirectory", (_app, html) => {
      const $h = $(html);
      if ($h.find(".sanctum-dungeon-mgr-btn").length) return;
      const btn = $(`<button class="sanctum-dungeon-mgr-btn" title="Dungeon Manager">⚔ Dungeon</button>`);
      btn.click(() => new DungeonManager().render(true));
      $h.find(".header-actions").append(btn);
    });
  }
}
