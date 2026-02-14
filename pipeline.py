# pipeline.py
import uuid
from modules.input_handler import InputHandler
from modules.profile_parser import ProfileParser
from modules.tone_analyzer import ToneAnalyzer
from modules.persona_builder import PersonaBuilder
from modules.llm_engine import LLMEngine
from modules.message_generator import MessageGenerator
from modules.memory_manager import MemoryManager
from modules.linkedin_fetcher import fetch_linkedin_about

class OutreachPipeline:
    def __init__(self, model_name="mistral"):
        self.input_handler = InputHandler()
        self.parser = ProfileParser()
        self.tone_analyzer = ToneAnalyzer()
        self.persona_builder = PersonaBuilder()
        self.llm = LLMEngine(model=model_name)
        self.generator = MessageGenerator(self.llm)
        self.memory = MemoryManager()

    def run(self, raw_text: str = None, linkedin_url: str = None):
        """
        raw_text: pasted LinkedIn About or profile text
        linkedin_url: optional LinkedIn public profile URL (best-effort fetch)
        """
        # Attempt to fetch about from LinkedIn if URL is provided and raw_text empty
        fetched_text = None
        if linkedin_url and (not raw_text or len(raw_text.strip()) < 50):
            fetched_text = fetch_linkedin_about(linkedin_url)
        # prefer fetched_text if available
        source_text = (fetched_text or raw_text or "").strip()

        clean_text = self.input_handler.clean_text(source_text)
        parsed_info = self.parser.extract_info(clean_text)
        tone_data = self.tone_analyzer.analyze(clean_text)
        persona = self.persona_builder.build_persona(parsed_info, tone_data, clean_text)

        # Check memory for similar profiles (best-effort)
        similar_profiles = {}
        try:
            similar_profiles = self.memory.find_similar(clean_text, n_results=3)
        except Exception:
            similar_profiles = {}

        # Generate messages using local LLM and pass memory context
        messages = self.generator.generate_all(persona, similar_profiles)

        # Store in memory (best-effort)
        profile_id = str(uuid.uuid4())
        try:
            self.memory.add_profile(profile_id, clean_text, persona)
        except Exception:
            pass

        return {
            "persona": persona,
            "tone_analysis": tone_data,
            "messages": messages,
            "similar_profiles": similar_profiles,
            "used_fetched_text": bool(fetched_text)
        }
