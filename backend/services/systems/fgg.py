from .base import RPGSystem


class FGGSystem(RPGSystem):
    def __init__(self):
        super().__init__(
            id="fgg",
            name="For Gold & Glory",
            tone=(
                "Classic 2nd-edition AD&D heroic fantasy: epic quests, distinct character kits, "
                "and a world where good and evil are real forces. Slightly more baroque than B/X."
            ),
            setting_notes=(
                "AD&D 2e retroclone. Race and class are separate. "
                "THAC0 combat with weapon-type vs AC modifiers. "
                "Non-weapon proficiencies. Specialty priests and wizard schools."
            ),
            dice_notation="d20 for attacks; percentile for thief skills; d10 for initiative",
            common_rules=(
                "AC descending (10 unarmored). Saving throw categories: PPDM/RSW/PP/BW/Spells. "
                "Proficiency slots advance by class group. "
                "Morale on 2d10 vs Morale score. Turning undead on 2d6."
            ),
            scene_prompt=(
                "Expand this FGG scene in classic AD&D 2e heroic fantasy tone: {description}\n"
                "Context: {context}\n2-4 sentences."
            ),
            npc_prompt=(
                "Write a FGG NPC for {npc_name} ({role}): "
                "class/kit hint, one virtue or flaw, one line of in-character dialog. "
                "Context: {context}"
            ),
            location_prompt=(
                "Describe {location_name} ({terrain}) as a FGG GM note. "
                "Heroic atmosphere, one historical or cultural detail, one encounter hook. "
                "Context: {context}"
            ),
        )
