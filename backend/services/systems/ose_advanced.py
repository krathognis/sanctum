from .base import RPGSystem


class OSEAdvancedSystem(RPGSystem):
    def __init__(self):
        super().__init__(
            id="ose_advanced",
            name="OSE Advanced Fantasy",
            tone=(
                "Pulpy 1970s-80s fantasy with more heroic range than Basic. "
                "Grim but not grimdark; wonder exists alongside danger. "
                "Characters have distinct identities — paladins are righteous, rangers are solitary, bards are mercurial."
            ),
            setting_notes=(
                "OSE Advanced Fantasy (Carcass Crawler). Race and class are separate. "
                "Alignment is Law/Neutral/Chaos. Gold = XP. "
                "Classes: Fighter, Cleric, Magic-User, Thief, Paladin, Ranger, Druid, Illusionist, "
                "Bard, Assassin, Acrobat, Barbarian, Knight, plus demi-human races. "
                "OSE Advanced uses the same core chassis as OSE but with expanded class options."
            ),
            dice_notation="d20 for attacks and saves; 2d6 for reactions and morale; d6 for initiative and dungeon checks",
            common_rules=(
                "AC descending (unarmored AC 9). THAC0 combat. "
                "Five saves: Death/Wands/Paralysis/Breath/Spells. "
                "Morale checks on 2d6 vs ML. Retainer loyalty 3-12. "
                "Dungeon turns (10 min each): wandering check every 2 turns (d6, encounter on 1). "
                "Torch = 6 turns, lantern = 24 turns. Rest 1 turn in 5. "
                "Surprise: 1-2 on d6; surprised side loses its action. "
                "Reaction: 2d6 + CHA modifier. 2 = hostile, 3-5 = unfriendly, 6-8 = uncertain, 9-11 = indifferent, 12 = friendly."
            ),
            scene_prompt=(
                "Expand this scene in OSE Advanced voice: {description}\n"
                "Party context: {context}\n"
                "Keep it 2-4 sentences. Distinguish class capabilities if relevant (paladins sense evil, rangers track naturally)."
            ),
            npc_prompt=(
                "Write a brief OSE Advanced NPC portrait for {npc_name} ({role}): "
                "appearance, one personality hook, and one line of in-character dialog. "
                "Context: {context}\n"
                "If the NPC is a classed character, let their class inform their manner — "
                "a paladin speaks with conviction, an assassin with economy."
            ),
            location_prompt=(
                "Describe {location_name} ({terrain}) as a GM note in OSE Advanced style. "
                "Include atmosphere, one notable feature, and one potential encounter hook. "
                "Context: {context}"
            ),
        )
