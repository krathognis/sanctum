from .base import RPGSystem


class OSESystem(RPGSystem):
    def __init__(self):
        super().__init__(
            id="ose",
            name="Old-School Essentials",
            tone=(
                "Pulpy 1970s fantasy: grim, wondrous, and matter-of-fact. "
                "Describe danger without melodrama. Magic is alien and costly."
            ),
            setting_notes=(
                "B/X D&D chassis. Races are classes (Elf, Dwarf, Halfling). "
                "Alignment is Law/Neutral/Chaos. No psionics. Gold = XP."
            ),
            dice_notation="d20 for attacks and saves; 2d6 for reactions and morale; d6 for initiative",
            common_rules=(
                "AC descending (unarmored AC 9). THAC0 combat. "
                "Six saves: Death/Wands/Paralysis/Breath/Spells. "
                "Morale checks on 2d6 vs ML. Retainer loyalty 3-12."
            ),
            scene_prompt=(
                "Expand this dungeon/wilderness scene in OSE voice: {description}\n"
                "Party context: {context}\nKeep it 2-4 sentences."
            ),
            npc_prompt=(
                "Write a brief OSE NPC portrait for {npc_name} ({role}): "
                "appearance, one personality hook, and one line of in-character dialog. "
                "Context: {context}"
            ),
            location_prompt=(
                "Describe {location_name} ({terrain}) as a GM note in OSE style. "
                "Include atmosphere, one notable feature, and one potential encounter hook. "
                "Context: {context}"
            ),
        )
