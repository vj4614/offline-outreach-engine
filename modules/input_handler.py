import re

class InputHandler:
    @staticmethod
    def clean_text(text: str) -> str:
        if not text:
            return ""
        # Normalize newlines and whitespace, remove leading/trailing space
        text = re.sub(r'\r\n', '\n', text)
        text = re.sub(r'\n+', '\n', text)
        text = re.sub(r'[ \t]+', ' ', text)
        return text.strip()