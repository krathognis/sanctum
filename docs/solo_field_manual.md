---
title: "Solo Play Field Manual"
subtitle: "OSE / OSE Advanced — Offline Reference"
---

<div class="part-header">Part 1 — The Oracle</div>

## Chaos Factor

Track on a d10. **Start at 5.** Range: 1–9.

- Scene ends **worse** than expected → raise CF by 1
- Scene ends **better** than expected → lower CF by 1
- Scene ends **as expected** → no change

**Chaos Factor:** `[ 1 ][ 2 ][ 3 ][ 4 ][ 5 ][ 6 ][ 7 ][ 8 ][ 9 ]`

---

## Fate Check

Roll **d100** (2d10: tens + units). Read result against the table below. Roll ≤ threshold = **YES**; roll > threshold = **NO**.

**Exceptional Yes:** Both dice show the same digit and result is Yes.
**Exceptional No:** Both dice show the same digit and result is No.
**Random Event trigger:** Either die shows a value ≤ the current Chaos Factor while the other die shows a value > CF.

| Odds | CF 1 | CF 2 | CF 3 | CF 4 | CF 5 | CF 6 | CF 7 | CF 8 | CF 9 |
|:-----|-----:|-----:|-----:|-----:|-----:|-----:|-----:|-----:|-----:|
| Impossible      |  1 |  1 |  1 |  1 | 10 | 20 | 30 | 40 | 50 |
| No way          |  1 |  1 |  1 |  5 | 15 | 25 | 35 | 45 | 55 |
| Very unlikely   |  1 |  1 |  5 | 15 | 25 | 35 | 45 | 55 | 65 |
| Unlikely        |  1 |  5 | 15 | 25 | 35 | 45 | 55 | 65 | 75 |
| 50/50           | 10 | 20 | 30 | 40 | 50 | 60 | 70 | 80 | 90 |
| Somewhat likely | 25 | 35 | 45 | 55 | 65 | 75 | 85 | 95 | 99 |
| Likely          | 35 | 45 | 55 | 65 | 75 | 85 | 95 | 99 | 99 |
| Very likely     | 45 | 55 | 65 | 75 | 85 | 95 | 99 | 99 | 99 |
| Near certain    | 50 | 60 | 70 | 80 | 90 | 99 | 99 | 99 | 99 |
| Has to be       | 55 | 65 | 75 | 85 | 95 | 99 | 99 | 99 | 99 |

---

## Scene Check

Before each scene, state your intended scene then roll **d10** vs the current CF.

- Roll **> CF** → Scene proceeds as expected
- Roll **≤ CF** → Something unexpected; roll d10 again:
  - Roll **≤ CF ÷ 2** (round down) → **Interrupt:** new scene entirely; roll Random Event
  - Roll **> CF ÷ 2** → **Altered:** scene happens but with a complication or twist

---

## Random Event

Roll **d10** for Focus, **d20** each for Action and Subject. Combine into a two-word prompt and interpret in context.

**Focus (d10)**

| d10 | Focus |
|----:|-------|
| 1 | Remote event (no direct connection to threads) |
| 2 | NPC takes an action |
| 3 | A new NPC is introduced |
| 4 | Event moves a thread forward |
| 5 | Event moves a thread backward |
| 6 | A thread closes or resolves |
| 7 | Something negative happens to the PC |
| 8 | Something positive happens to the PC |
| 9 | Ambiguous event (unclear meaning) |
| 10 | New entity enters the story |

**Action (d20)**

| d20 | Action | d20 | Action |
|----:|--------|----:|--------|
| 1 | Attain | 11 | Move |
| 2 | Betray | 12 | Neglect |
| 3 | Create | 13 | Oppose |
| 4 | Destroy | 14 | Pursue |
| 5 | Discover | 15 | Reduce |
| 6 | End | 16 | Reveal |
| 7 | Escape | 17 | Separate |
| 8 | Harm | 18 | Strengthen |
| 9 | Help | 19 | Take |
| 10 | Introduce | 20 | Transform |

**Subject (d20)**

| d20 | Subject | d20 | Subject |
|----:|---------|----:|---------|
| 1 | A plan | 11 | The journey |
| 2 | A relationship | 12 | Knowledge |
| 3 | A resource | 13 | Leadership |
| 4 | An enemy | 14 | Mundane needs |
| 5 | An obstacle | 15 | Nature |
| 6 | Ambitions | 16 | Power |
| 7 | Battle | 17 | The quest |
| 8 | Danger | 18 | Rumour |
| 9 | Freedom | 19 | Safety |
| 10 | Hardship | 20 | The unexpected |

---

## Thread & Character Lists

**Active Threads**

| # | Thread | Status |
|---|--------|--------|
| 1 | | |
| 2 | | |
| 3 | | |
| 4 | | |
| 5 | | |
| 6 | | |

**Characters / NPCs**

| # | Name | Role | Disposition |
|---|------|------|-------------|
| 1 | | | |
| 2 | | | |
| 3 | | | |
| 4 | | | |
| 5 | | | |
| 6 | | | |

<div class="pagebreak"></div>
<div class="part-header">Part 2 — Overland Travel</div>

## Daily Procedure

The day is divided into **4 watches**: Dawn · Morning · Afternoon · Dusk.

Each watch:

1. **Roll weather** (first watch of each new day only — see tables below)
2. **Apply weather effects** (I, V, W — see Effects)
3. **Move** — mark hexes crossed; check Getting Lost if travelling wild
4. **Journey Check** — roll d6 for watch events

**Journey Check (d6)**

| d6 | Outcome |
|---:|---------|
| 1 | **Encounter** — roll on wandering monster table for terrain |
| 2 | **Setback** — path blocked, wrong turn, or terrain obstacle |
| 3–4 | Uneventful travel |
| 5 | **Discovery** — landmark, abandoned structure, or shortcut spotted |
| 6 | **Windfall** — cache, friendly traveller, or exceptionally clear trail |

---

## Getting Lost

Roll d6 at the start of each watch when travelling wild (not on a road or track with a guide).

| Terrain | Base chance | +V weather |
|---------|:-----------:|:----------:|
| Road | 0-in-6 (no roll) | 0-in-6 |
| Track / trail | 1-in-6 | 2-in-6 |
| Plains / fields | 1-in-6 | 2-in-6 |
| Forest | 2-in-6 | 3-in-6 |
| Hills | 2-in-6 | 3-in-6 |
| Mountains | 3-in-6 | 4-in-6 |
| Swamp / bog | 3-in-6 | 4-in-6 |

If lost: travel proceeds in a random direction (d8 for compass point); players do not know they are off course unless a successful navigation roll is made.

---

## Weather Tables

Roll **2d6 once per day** (first watch). Match result to current season.

**Effects key:** **I** = Travel impeded (−2 Travel Points; forced march if reduced to 0) · **V** = Poor visibility (encounter distance halved; +1-in-6 lost chance) · **W** = Wet (campfire difficult to light)

**Winter**

| 2d6 | Conditions | Effects |
|----:|-----------|---------|
| 2 | Deep freeze, hoarfrost | — |
| 3 | Snow storm | I V W |
| 4 | Relentless wind | — |
| 5 | Bitter, silent | — |
| 6 | Frigid, icy | — |
| 7 | Clear, cold | — |
| 8 | Freezing rain | V W |
| 9 | Cold wind, gloomy | — |
| 10 | Frigid mist | V |
| 11 | Icy, steady snow | V W |
| 12 | Relentless blizzard | I V W |

**Spring**

| 2d6 | Conditions | Effects |
|----:|-----------|---------|
| 2 | Cold, gentle snow | W |
| 3 | Chilly, damp | W |
| 4 | Windy, cloudy | — |
| 5 | Brisk, clear | — |
| 6 | Clement, cheery | — |
| 7 | Warm, sunny | — |
| 8 | Bright, fresh | — |
| 9 | Blustery, drizzle | W |
| 10 | Pouring rain | V W |
| 11 | Gloomy, cool | — |
| 12 | Chill mist | V |

**Summer**

| 2d6 | Conditions | Effects |
|----:|-----------|---------|
| 2 | Cool winds | — |
| 3 | Low cloud, mist | V |
| 4 | Warm, gentle rain | W |
| 5 | Brooding thunder | — |
| 6 | Balmy, clear | — |
| 7 | Hot, humid | — |
| 8 | Overcast, muggy | — |
| 9 | Sweltering, still | — |
| 10 | Baking, dry | — |
| 11 | Warm wind | — |
| 12 | Thunder storm | V W |

**Autumn**

| 2d6 | Conditions | Effects |
|----:|-----------|---------|
| 2 | Torrential rain | V W |
| 3 | Rolling fog | V |
| 4 | Driving rain | V W |
| 5 | Bracing wind | — |
| 6 | Balmy, clement | — |
| 7 | Clear, chilly | — |
| 8 | Drizzle, damp | W |
| 9 | Cloudy, misty | V |
| 10 | Brooding clouds | — |
| 11 | Frosty, chill | — |
| 12 | Icy, gentle snow | W |

---

## OSE Movement Reference

| Terrain | Movement/day | Hexes/day (6-mile) |
|---------|-----------:|-------------------:|
| Road | Base | Base ÷ 6 |
| Plains / track | Base | Base ÷ 6 |
| Forest / hills | Base × ⅔ | |
| Mountains / swamp | Base × ½ | |

Base movement = character movement rate ÷ 5 miles per day (e.g. 120' → 24 miles → 4 standard hexes). Forced march: +⅓ distance; save vs Death or suffer fatigue penalty next day.

<div class="pagebreak"></div>
<div class="part-header">Part 3 — Dungeon</div>

## OSE Turn Procedure

One turn = 10 minutes. Each turn, the party takes one action.

| After each turn | Check |
|-----------------|-------|
| Every 2 turns | Wandering monster check (d6; encounter on **1**) |
| Every 5 turns | Party must rest 1 turn or suffer −1 to attack rolls and saves |
| Light sources deplete | Track turns remaining (see light table) |

**Actions that take 1 turn:** Move through a room · Search a 10×10 area · Pick a lock · Spike a door · First aid / bandaging

**Wandering check:** Roll d6 (or d8 for Alexander variant). On **1** → encounter. Roll on appropriate wandering table for dungeon level or terrain.

---

## Light Sources

| Source | Duration | Radius |
|--------|:--------:|:------:|
| Torch | 6 turns | 30' |
| Lantern (1 flask oil) | 24 turns | 30' |
| Candle | 12 turns | 5' |
| Magical light | Indefinite | 30' |
| Darkness | — | 0' (infravision: 60', grayscale) |

**Light remaining:** `[ ][ ][ ][ ][ ][ ][ ][ ][ ][ ][ ][ ][ ][ ][ ][ ][ ][ ][ ][ ][ ][ ][ ][ ][ ]` *(mark off each turn)*

---

## Failure Clock *(optional)*

Set a countdown at the start of a delve (recommended: 8–12 beats). Each setback, failed roll, or wandering encounter ticks it down by 1. When it reaches zero, the scenario consequence triggers.

**Max beats:** \_\_\_\_  
**Current:** `[ ][ ][ ][ ][ ][ ][ ][ ][ ][ ][ ][ ]`

---

## Dungeon Turn Log

| Turn | Action | Wander | Light left |
|-----:|--------|:------:|:----------:|
| 1 | | | |
| 2 | | | |
| 3 | | | |
| 4 | | | |
| 5 | **Rest due** | | |
| 6 | | | |
| 7 | | | |
| 8 | | | |
| 9 | | | |
| 10 | **Rest due** | | |
| 11 | | | |
| 12 | | | |

---

## Room Stocking (d6)

| d6 | Contents |
|---:|----------|
| 1–2 | Monster (roll on wandering table for level) |
| 3 | Trap |
| 4 | Special (puzzle, trick, or unusual feature) |
| 5–6 | Empty (roll d6: 1–3 = dressing; 4–6 = truly bare) |

Monsters: 50% chance of treasure. Empty rooms with dressing: 15% chance of unguarded treasure.

---

## Dungeon Doors

| d6 | Door condition |
|---:|---------------|
| 1–2 | Stuck; must force (Str check or open doors roll) |
| 3 | Locked; must pick or force |
| 4–5 | Normal; opens freely |
| 6 | Open already; something came through recently |

Monsters ignore stuck doors. Doors close on their own unless spiked open.

---

## Common Traps (d8)

| d8 | Trap | Damage / Effect |
|---:|------|-----------------|
| 1 | Pit (10' deep) | 1d6 fall; save vs Death to grab edge |
| 2 | Pit (20' deep, spiked) | 2d6 fall + 1d6 spikes |
| 3 | Poison dart | Save vs Poison or d6 Str drain |
| 4 | Falling block | 2d6 crush; Dex save to dodge |
| 5 | Sleep gas | Save vs Paralysis or sleep 1d6 turns |
| 6 | Alarm (noise) | Wandering check immediately, +1 to roll |
| 7 | Scything blade | 1d8; save vs Death to halve |
| 8 | Illusion / false passage | Leads away from actual destination |

<div class="pagebreak"></div>
<div class="part-header">Part 4 — Combat & Social</div>

## Reaction Roll (2d6)

Roll at first encounter before either side acts. Apply CHA modifier.

| 2d6 | Reaction | Description |
|----:|----------|-------------|
| 2 | Hostile | Attacks immediately |
| 3–5 | Unfriendly | Hostile posture; attacks if provoked |
| 6–8 | Uncertain | Watching, undecided |
| 9–11 | Indifferent | Willing to parley |
| 12 | Friendly | Enthusiastic; may offer aid |

---

## Morale Check (2d6)

Check when: first ally drops; half the group is dead; leader falls; surprised. Roll ≤ morale score = holds; > score = breaks.

| 2d6 | Result | Description |
|----:|--------|-------------|
| 2 | Broken | Surrenders or flees immediately |
| 3–5 | Retreating | Fights defensively, withdrawing |
| 6–8 | Holding | Continues; resolve wavering |
| 9–11 | Fierce | Fights with determination |
| 12 | Fanatical | Fights to the death |

---

## OSE Saving Throws Reference

Five saves, listed as target numbers (roll d20 equal or over to succeed):

| Class | Death / Poison | Wands | Paralysis / Stone | Dragon Breath | Spells / Rods |
|-------|:--------------:|:-----:|:-----------------:|:-------------:|:-------------:|
| Fighter 1–3 | 12 | 13 | 14 | 15 | 16 |
| Fighter 4–6 | 10 | 11 | 12 | 13 | 14 |
| Cleric 1–4 | 11 | 12 | 14 | 16 | 15 |
| Thief 1–4 | 13 | 14 | 13 | 16 | 15 |
| Magic-User 1–5 | 13 | 14 | 13 | 16 | 15 |

---

## THAC0 Quick Reference

Roll d20 + modifiers. Hit if result ≥ target's AC (ascending) or use THAC0 − roll = AC hit (descending).

| Level | Fighter THAC0 | Cleric THAC0 | Thief / MU THAC0 |
|------:|:-------------:|:------------:|:----------------:|
| 1–3 | 19 | 19 | 19 |
| 4–6 | 17 | 17 | 19 |
| 7–9 | 14 | 14 | 17 |
| 10–12 | 12 | 12 | 14 |
| 13+ | 10 | 10 | 12 |

**Attack bonus (ascending AC):** Fighter = Level, Cleric = Level − 1, Thief/MU = Level − 2. Base attack vs AC 9 = 10. Target AC 0 (descending) = target AC 19 (ascending).

<div class="pagebreak"></div>
<div class="part-header">Part 5 — Quick Tables</div>

## NPC Motivation (d12)

| d12 | Motivation |
|----:|------------|
| 1 | To leave this place alive |
| 2 | Revenge against a specific person |
| 3 | Money — badly, immediately |
| 4 | To protect someone nearby |
| 5 | Information about a specific location |
| 6 | To sell something of dubious origin |
| 7 | To be believed about something outlandish |
| 8 | Religious obligation, sincere or feigned |
| 9 | To find a missing person |
| 10 | Employment, any kind |
| 11 | To deliver a message, unopened |
| 12 | To forget something terrible they witnessed |

---

## Dungeon Dressing (d20)

| d20 | Dressing |
|----:|----------|
| 1 | A rusted iron torch bracket, empty |
| 2 | Scratches on the floor — something heavy dragged |
| 3 | A faded chalk marking; an arrow, pointing nowhere |
| 4 | The smell of old smoke and tallow |
| 5 | A scattering of gnawed bones, humanoid |
| 6 | Faint phosphorescent mold along the base of a wall |
| 7 | A hook driven into the ceiling — rope long since rotted |
| 8 | A child's wooden toy, inexplicably present |
| 9 | Initials carved into stone beside the door |
| 10 | The echo of dripping water from somewhere deeper |
| 11 | A smashed lantern, glass ground to powder underfoot |
| 12 | A crude map scratched into the wall — unreadable |
| 13 | A large dark stain, old and dried |
| 14 | Cobwebs thick as curtains in one corner |
| 15 | A single iron coin, face unfamiliar, worth nothing |
| 16 | A pile of empty sacks, rotted |
| 17 | A wooden peg in a crack — once held something |
| 18 | An unpleasant draft from under one flagstone |
| 19 | Scattered teeth, more than could belong to one creature |
| 20 | A patch of gravel, out of place on the stone floor |

---

## Wandering Monsters — Dungeon (d12 / d10)

**Levels 1–2 (d12)**

| d12 | Encounter |
|----:|-----------|
| 1 | 1d6 Goblins (skulking, carrying stolen goods) |
| 2 | 1d4 Orcs (patrol, suspicious) |
| 3 | 2d6 Giant Rats |
| 4 | 1d3 Skeletons (animated, purposeless) |
| 5 | 1 Stirge (hungry, alone — more nearby) |
| 6 | 1d6 Kobolds (retreating to warn others) |
| 7 | 1d4 Giant Centipedes |
| 8 | 1 Zombie (shambling toward sound) |
| 9 | 1d6 Bandits (lost, hostile) |
| 10 | 1 Giant Spider (above, waiting) |
| 11 | 2d4 Stirges (hunting in formation) |
| 12 | 1 Ghoul (hungry, fast, paralysing touch) |

**Levels 3–4 (d12)**

| d12 | Encounter |
|----:|-----------|
| 1 | 1d6 Hobgoblins (disciplined patrol, armoured) |
| 2 | 1d4 Wights (undead, drain levels on hit) |
| 3 | 1d3 Ogres (hungry, mercenary) |
| 4 | 2d4 Ghouls (pack, paralysing touch) |
| 5 | 1d6 Gnolls (arrogant, with hyena) |
| 6 | 1 Gelatinous Cube (fills corridor, nearly invisible) |
| 7 | 1d4 Gray Ooze (acid, immune to fire/cold) |
| 8 | 1d3 Werewolves (cursed travellers by night) |
| 9 | 1d6 Lizard Men (territorial, amphibious) |
| 10 | 1 Wraith (incorporeal, level drain) |
| 11 | 2d6 Skeletons (animated, purposeful — on patrol) |
| 12 | 1d4 Gargoyles (perched, look like statuary) |

---

## Wandering Monsters — Wilderness (d12 / d10)

**Forest (d12)** · **Hills (d12)** — see reverse or supplemental sheet

| d10 | Swamp |
|----:|-------|
| 1 | 2d6 Giant Frogs |
| 2 | 1d6 Lizard Men (territorial) |
| 3 | 1 Black Dragon (acid breath, swims) |
| 4 | 2d4 Will-o-Wisps (lure to drowning) |
| 5 | 1d3 Hydra (d8+4 heads) |
| 6 | 1d6 Giant Leeches (drain 1d6/round) |
| 7 | 1d4 Crocodiles (lurking, fast in water) |
| 8 | 1 Hag (witch; bargain or fight) |
| 9 | 2d6 Stirges (rising from reed bed) |
| 10 | 1d4 Wererats (intelligent, skulking) |

| d10 | Desert |
|----:|--------|
| 1 | 2d6 Giant Scorpions (buried at dawn / dusk) |
| 2 | 1d4 Giant Lizards (basking on hot rocks) |
| 3 | 1d6 Desert Raiders (mounted, demanding tribute) |
| 4 | 1 Lamia (disguised as distressed traveller) |
| 5 | 1d3 Gnoll Nomads (camel-mounted veterans) |
| 6 | 1d6 Giant Ants (soldier ants if disturbed) |
| 7 | 1 Efreeti (free or escaped; capricious) |
| 8 | 1d3 Mummies (from a half-buried tomb at dusk) |
| 9 | 1 Sphinx (blocking the only pass; demands riddle) |
| 10 | 1 Purple Worm (trembling before it erupts from sand) |

<div class="pagebreak"></div>
<div class="part-header">Part 6 — Session Tracking</div>

## Party Roster

| Character | Class / Level | HP Max | HP Now | AC | Move | Light |
|-----------|:-------------:|:------:|:------:|:--:|:----:|:-----:|
| | | | | | | |
| | | | | | | |
| | | | | | | |
| | | | | | | |
| | | | | | | |

**Retainers**

| Name | Class | HP | Morale | Wage |
|------|:-----:|:--:|:------:|-----:|
| | | | | |
| | | | | |
| | | | | |

---

## Overland Watch Log

| Day | Watch | Terrain | Weather | Lost? | Journey Check | Notes |
|----:|:-----:|---------|---------|:-----:|:-------------:|-------|
| | 1 | | | | | |
| | 2 | | | | | |
| | 3 | | | | | |
| | 4 | | | | | |
| | 1 | | | | | |
| | 2 | | | | | |
| | 3 | | | | | |
| | 4 | | | | | |
| | 1 | | | | | |
| | 2 | | | | | |
| | 3 | | | | | |
| | 4 | | | | | |

---

## Dungeon Session Log

**Delve:** \_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_ &nbsp;&nbsp; **Date:** \_\_\_\_\_\_\_\_ &nbsp;&nbsp; **Failure Clock:** \_\_\_ / \_\_\_

| Turn | Action | Wander (d6) | Light left | Clock |
|-----:|--------|:-----------:|:----------:|:-----:|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |
| 4 | | | | |
| 5 | **Rest** | | | |
| 6 | | | | |
| 7 | | | | |
| 8 | | | | |
| 9 | | | | |
| 10 | **Rest** | | | |
| 11 | | | | |
| 12 | | | | |
| 13 | | | | |
| 14 | | | | |
| 15 | **Rest** | | | |

---

## Active Scene

**Scene #:** \_\_\_\_ &nbsp;&nbsp; **Chaos Factor:** \_\_\_\_

**Intended scene:** \_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_

**Scene Check result:** \_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_

**Key questions / Fate Checks this scene:**

| Question | Odds | CF | Roll | Result |
|----------|:----:|:--:|:----:|--------|
| | | | | |
| | | | | |
| | | | | |
| | | | | |

**Scene outcome / CF adjustment:** \_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_

---

*Sources: Mythic GME 2e (Word Mill Games) · Dolmenwood Campaign Book (Necrotic Gnome) · Old-School Essentials (Necrotic Gnome) · So You Want to Be a Game Master (Justin Alexander) · Mythic Magazine Vol. 25 (Word Mill Games)*
