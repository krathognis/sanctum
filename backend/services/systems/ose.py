from .base import RPGSystem


class OSESystem(RPGSystem):
    def __init__(self):
        super().__init__(
            id="ose",
            name="Old-School Essentials",
            tone=(
                "Pulpy 1970s fantasy: grim, wondrous, and matter-of-fact. "
                "Describe danger without melodrama. Magic is alien and costly. "
                "Death is always possible. Treasure is the point."
            ),
            setting_notes=(
                "B/X D&D chassis. Races are classes (Elf, Dwarf, Halfling). "
                "Classes: Fighter, Cleric, Magic-User, Thief, Elf, Dwarf, Halfling. "
                "Alignment is Law/Neutral/Chaos only. No psionics. Gold = XP (not monsters). "
                "Typical play: dungeon delving, wilderness hexcrawl, domain play at name level."
            ),
            dice_notation="d20 for attacks and saves; 2d6 for reactions and morale; d6 for initiative, dungeon checks, and surprise",
            common_rules=(
                "AC descending (unarmored AC 9, plate + shield AC 2). THAC0 combat. "
                "Five saves: Death or Poison / Magic Wands / Paralysis or Petrify / Dragon Breath / Rods Staves or Spells. "
                "Morale checks on 2d6 vs ML (fail = flee). Retainer loyalty 3-12. "
                "Dungeon turns = 10 minutes. Wandering monster check every 2 turns (d6, encounter on 1). "
                "Torch lasts 6 turns (30' radius). Lantern lasts 24 turns (30' radius, 1 flask oil). "
                "Characters must rest 1 turn after 5 turns of activity. "
                "Surprise: 1-2 on d6; surprised side cannot act that round. "
                "Encounter distance: 2d6×10' in dungeon, 4d6×10 yards outdoors (reduce if surprised). "
                "Reaction: 2d6 (+ CHA mod): 2 attack, 3-5 hostile, 6-8 uncertain, 9-11 indifferent, 12 friendly."
            ),
            scene_prompt=(
                "Expand this dungeon/wilderness scene in OSE voice: {description}\n"
                "Party context: {context}\n"
                "Keep it 2-4 sentences. Be concrete and specific. "
                "Name things (room shape, stone colour, smell). No purple prose."
            ),
            npc_prompt=(
                "Write a brief OSE NPC portrait for {npc_name} ({role}): "
                "one sentence of appearance, one personality hook, and one line of in-character dialog. "
                "Context: {context}\n"
                "Tone: matter-of-fact. NPCs are not heroes — they are survivors, opportunists, or fools."
            ),
            location_prompt=(
                "Describe {location_name} ({terrain}) as a terse GM note in OSE style. "
                "Include: atmosphere (2-3 words), one notable physical feature, one encounter or rumour hook. "
                "Context: {context}\n"
                "Write for the referee, not the players."
            ),
        )
