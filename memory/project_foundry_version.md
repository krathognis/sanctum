---
name: foundry-version
description: Foundry VTT version in use — v14, not v13
metadata:
  type: project
---

The Foundry VTT instance on tower.local:30000 is **version 14**, not v13.

**Why:** Repeatedly assumed v13 based on early session context; user corrected this.

**How to apply:** All API compatibility fixes should target v14. The v13 migration notes are largely still applicable (ApplicationV2, PIXI v8, controls rewrite) but v14 introduced further changes — e.g. `getSceneControlButtons` hook argument structure changed again. Do not assume v13 behavior; verify against v14 when in doubt.
