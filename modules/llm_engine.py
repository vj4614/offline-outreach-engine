import requests
import json
from typing import Optional

class LLMEngine:
    def __init__(self, model: str = "mistral", base_url: str = "http://localhost:11434"):
        self.model = model
        self.base_url = base_url.rstrip("/")

    def generate(self, prompt: str, timeout: int = 20) -> str:
        if not prompt:
            return ""
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "max_tokens": 512,
            "temperature": 0.6,
            "stream": False
        }
        headers = {"Content-Type": "application/json"}
        try:
            resp = requests.post(url, json=payload, headers=headers, timeout=timeout)
            resp.raise_for_status()
            data = resp.json()
            # Ollama's API may return "response" or "text" depending on version
            return data.get("response") or data.get("text") or json.dumps(data)
        except Exception as e:
            return f"[LLM Error] {e}"