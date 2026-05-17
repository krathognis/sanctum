from dataclasses import dataclass, field


@dataclass
class RPGSystem:
    id: str
    name: str
    tone: str                  # One-sentence voice/aesthetic guide for AI prompts
    setting_notes: str         # Canon constraints the AI must respect
    dice_notation: str         # House dice convention (e.g. "d20" vs "2d6")
    common_rules: str          # Short rules summary injected into AI context

    # Prompt templates — use {placeholders} matching request fields
    scene_prompt: str = ""
    npc_prompt: str = ""
    location_prompt: str = ""

    def system_prompt(self) -> str:
        return (
            f"You are a rules-aware flavor-text assistant for {self.name}.\n"
            f"Tone: {self.tone}\n"
            f"Setting constraints: {self.setting_notes}\n"
            f"Dice: {self.dice_notation}\n"
            f"Rules context: {self.common_rules}\n"
            "You expand descriptions and dialog only. You do not make oracle rulings, "
            "determine outcomes, or contradict established canon. Keep responses concise "
            "and evocative — 2-4 sentences unless asked for more."
        )
