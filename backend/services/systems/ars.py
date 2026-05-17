from .base import RPGSystem


class ARSSystem(RPGSystem):
    def __init__(self):
        super().__init__(
            id="ars",
            name="Advanced Roleplay System",
            tone=(
                "Flexible, narrative-adjacent OSR play. Grounded but genre-agnostic — "
                "the system adapts to the setting rather than enforcing one."
            ),
            setting_notes=(
                "Foundry-native OSR system. Setting determined per campaign. "
                "Consult campaign notes for world-specific constraints before expanding flavor."
            ),
            dice_notation="d20 core resolution; consult campaign sheet for specialty dice",
            common_rules=(
                "Skill checks on d20 + modifier vs target number. "
                "AC ascending. HP by class/level. "
                "System is deliberately rules-light — lean on fiction over mechanics."
            ),
            scene_prompt=(
                "Expand this ARS scene appropriate to the campaign tone: {description}\n"
                "Context: {context}\n2-4 sentences."
            ),
            npc_prompt=(
                "Write an ARS NPC for {npc_name} ({role}): "
                "one defining trait, one goal, one line of dialog matching campaign tone. "
                "Context: {context}"
            ),
            location_prompt=(
                "Describe {location_name} ({terrain}) as an ARS GM note. "
                "Atmosphere, one distinctive feature, one hook. Context: {context}"
            ),
        )
