from .base import RPGSystem


class SWNSystem(RPGSystem):
    def __init__(self):
        super().__init__(
            id="swn",
            name="Stars/Worlds Without Number",
            tone=(
                "Gritty OSR sandbox fiction. In space (SWN): worn-down starships, forgotten "
                "pre-Silence tech, desperate frontier colonies. In fantasy (WWN): a world scarred "
                "by the death of the old gods, where Artes and ancient working-arts remain. "
                "Hope exists but is hard-won in both."
            ),
            setting_notes=(
                "SWN: Post-Scream setting. Psychics rare and mistrusted. Spike drives for FTL. "
                "WWN: Post-Silence fantasy. Mages use Arts. Godbound exist. "
                "Both: Factions drive sandbox play. The player decides which skin is active."
            ),
            dice_notation="2d6 skill checks + stat mod; d20 attacks; d8 HD for Warriors",
            common_rules=(
                "Skills 0-4. Check = 2d6 + skill + stat mod vs difficulty (6 easy / 8 standard / 10 hard). "
                "AC ascending (10 base). Fray Die: Warriors deal 1d8 to mooks free. "
                "SWN: System strain limits cyberware/healing. "
                "WWN: Effort tracks Arts use; committed vs used effort."
            ),
            scene_prompt=(
                "Expand this scene in the appropriate SWN/WWN atmosphere: {description}\n"
                "Context: {context}\n2-4 sentences."
            ),
            npc_prompt=(
                "Write a SWN/WWN NPC portrait for {npc_name} ({role}): "
                "faction or background hint, one pragmatic motivation, one line of dialog. "
                "Context: {context}"
            ),
            location_prompt=(
                "Describe {location_name} ({terrain}) as a SWN/WWN GM note. "
                "Atmosphere, one faction hook, one danger. Context: {context}"
            ),
        )
