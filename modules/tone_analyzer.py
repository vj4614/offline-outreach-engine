import re
from typing import Dict

class ToneAnalyzer:
    SLANG = {"u","ur","thx","lol","awesome","cool","super","brb","omg","btw"}

    @staticmethod
    def analyze(text: str) -> Dict:
        if not text:
            return {"tone":"Professional/Formal","emoji_usage":False,"complexity":"Low"}
        # emoji detection (simple heuristic using non-alnum punctuation)
        emojis = re.findall(r'[\U0001F000-\U0001FFFF]|[:;=8][\-]?[)PD]', text)
        words = [w.strip(".,!?:;()[]\"'").lower() for w in text.split() if w.strip()]
        slang_count = sum(1 for w in words if w in ToneAnalyzer.SLANG)
        avg_word_len = (sum(len(w) for w in words)/len(words)) if words else 0
        is_casual = slang_count > 0 or len(emojis) > 0 or avg_word_len < 4.5
        complexity = "High" if avg_word_len > 6 else ("Medium" if avg_word_len > 4 else "Low")
        return {
            "tone": "Casual/Conversational" if is_casual else "Professional/Formal",
            "emoji_usage": len(emojis) > 0,
            "complexity": complexity
        }