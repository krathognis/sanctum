from .base import RPGSystem


class OSRICSystem(RPGSystem):
    def __init__(self):
        super().__init__(
            id="osric",
            name="OSRIC 3.0",
            tone=(
                "AD&D 1e in spirit: deadly, procedural, and earnest. "
                "High magic exists but is hard-won. Dungeons are hostile environments, not set-pieces."
            ),
            setting_notes=(
                "OSRIC 3.0 is unreleased — rules details are placeholders. "
                "Update this module when the final text is available. "
                "Assume AD&D 1e chassis with OSRIC-specific revisions."
            ),
            dice_notation="d20 for attacks; percentile for thief skills; d6 for initiative (segments)",
            common_rules=(
                "PLACEHOLDER — OSRIC 3.0 not yet released. "
                "Using AD&D 1e / OSRIC 2e approximations: AC descending (10 unarmored), "
                "THAC0 by class/level, saving throws by class (PPDM/RSW/PP/BW/Spells), "
                "segments and speed factor initiative."
            ),
            scene_prompt=(
                "Expand this OSRIC scene in classic AD&D 1e tone: {description}\n"
                "Context: {context}\n2-4 sentences. "
                "(Note: OSRIC 3.0 rules are pending release — apply AD&D 1e conventions.)"
            ),
            npc_prompt=(
                "Write an OSRIC NPC portrait for {npc_name} ({role}): "
                "class and level hint, one notable trait, one line of dialog. "
                "Context: {context}"
            ),
            location_prompt=(
                "Describe {location_name} ({terrain}) as an OSRIC GM note. "
                "Dungeon ecology detail, one wandering monster hint, one treasure hook. "
                "Context: {context}"
            ),
        )
