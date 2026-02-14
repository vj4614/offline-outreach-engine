# Offline LLM-Powered Hyper-Personalized Cold Outreach Engine

This is a hackathon-ready prototype that runs **offline** using a local LLM (via Ollama) and a local memory store. It extracts structured persona information from pasted profile text (e.g., LinkedIn "About"), detects tone, generates multi-channel outreach messages (Email, LinkedIn DM, WhatsApp/SMS), and stores/re-uses previous profiles.

---
## Quick setup (summary)

1. Install Ollama and pull a model (example: `mistral`):
   - Install Ollama: https://ollama.com
   - `ollama pull mistral`
   - `ollama serve` (start the Ollama daemon)

2. Create Python environment (3.9+):
```bash
python -m venv .venv
source .venv/bin/activate   # mac/linux
.venv\\Scripts\\activate    # windows
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

3. Run the app:
```bash
streamlit run app.py
```

Paste a LinkedIn "About" / profile snippet into the UI and click **Generate Outreach Strategy**.

---
## Notes & improvements in this repo

- **Offline-first**: Uses Ollama local API for generation. Does not call external AI APIs.
- **Memory**: Tries to use ChromaDB; if unavailable, falls back to a local JSON file for persistence.
- **Robustness**: Defensive checks for missing or short input, friendly error messages, and timeouts on network calls.
- **Extensible**: Separate modules for input handling, parsing, persona building, tone analysis, LLM engine, message generation and memory.

See the `modules/` folder for modular source files and `app.py` for the Streamlit demo UI.

---