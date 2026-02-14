# modules/tone_analyzer.py
import re
from typing import Dict

class ToneAnalyzer:
    SLANG = {"u","ur","thx","lol","awesome","cool","super","brb","omg","btw","yaar","bro"}
    HINGLISH_WORDS = {"hai", "kya", "yaar", "bhai", "ji", "acha", "nahi", "thanks", "shukriya"}

    @staticmethod
    def analyze(text: str) -> Dict:
        """
        Returns:
          {
            'tone': 'Casual/Conversational' | 'Professional/Formal',
            'emoji_usage': bool,
            'complexity': 'Low'|'Medium'|'High',
            'language_hint': 'english'|'hinglish'|'hindi'|'unknown'
          }
        """
        if not text or not text.strip():
            return {"tone":"Professional/Formal","emoji_usage":False,"complexity":"Low","language_hint":"unknown"}

        # detect Devanagari characters (Hindi script)
        devanagari = bool(re.search(r'[\u0900-\u097F]', text))
        words = [w.strip(".,!?:;()[]\"'").lower() for w in text.split() if w.strip()]
        slang_count = sum(1 for w in words if w in ToneAnalyzer.SLANG)
        hinglish_count = sum(1 for w in words if w in ToneAnalyzer.HINGLISH_WORDS)
        # emoji detection (broad)
        emojis = re.findall(r'[\U0001F000-\U0001FFFF]', text)
        punctuation_only = re.findall(r'[^\w\s]', text)
        avg_word_len = (sum(len(w) for w in words) / len(words)) if words else 0

        # tone heuristics
        is_casual = slang_count > 0 or len(emojis) > 0 or avg_word_len < 4.5 or hinglish_count > 0
        complexity = "High" if avg_word_len > 6 else ("Medium" if avg_word_len > 4 else "Low")

        # language hint
        if devanagari:
            language_hint = "hindi"
        elif hinglish_count > 0:
            language_hint = "hinglish"
        else:
            language_hint = "english"

        return {
            "tone": "Casual/Conversational" if is_casual else "Professional/Formal",
            "emoji_usage": len(emojis) > 0,
            "complexity": complexity,
            "language_hint": language_hint
        }
