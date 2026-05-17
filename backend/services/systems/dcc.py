from .base import RPGSystem


class DCCSystem(RPGSystem):
    def __init__(self):
        super().__init__(
            id="dcc",
            name="Dungeon Crawl Classics",
            tone=(
                "Sword & sorcery in the vein of Appendix N: brutal, weird, cosmically strange. "
                "Gods are real and capricious. Magic corrupts. Death is cheap."
            ),
            setting_notes=(
                "0-level funnel survivors become 1st-level adventurers. "
                "Mighty deeds, spell corruption, deity disapproval are core. "
                "Thief skills on d20 + stat modifier. No race-as-class — races modify class."
            ),
            dice_notation="Zocchi dice (d3/d5/d7/d14/d16/d24/d30); The Dice Chain is core",
            common_rules=(
                "Luck stat spent/burned for rolls. Mighty deeds declared before attack roll. "
                "Spell check = d20 + caster level + Int mod vs spell table. "
                "Fumble on natural 1; critical on natural 20 (and sometimes lower)."
            ),
            scene_prompt=(
                "Expand this DCC scene with weird swords-and-sorcery energy: {description}\n"
                "Context: {context}\n2-4 sentences."
            ),
            npc_prompt=(
                "Create a DCC NPC for {npc_name} ({role}): "
                "one grotesque or striking visual detail, one belief or fear, one line of dialog. "
                "Context: {context}"
            ),
            location_prompt=(
                "Describe {location_name} ({terrain}) as a DCC GM note. "
                "Weird atmosphere, one uncanny detail, one danger. Context: {context}"
            ),
        )
