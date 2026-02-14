import uuid
from modules.input_handler import InputHandler
from modules.profile_parser import ProfileParser
from modules.tone_analyzer import ToneAnalyzer
from modules.persona_builder import PersonaBuilder
from modules.llm_engine import LLMEngine
from modules.message_generator import MessageGenerator
from modules.memory_manager import MemoryManager

class OutreachPipeline:
    def __init__(self, model_name="mistral"):
        self.input_handler = InputHandler()
        self.parser = ProfileParser()
        self.tone_analyzer = ToneAnalyzer()
        self.persona_builder = PersonaBuilder()
        self.llm = LLMEngine(model=model_name)
        self.generator = MessageGenerator(self.llm)
        self.memory = MemoryManager()

    def run(self, raw_text: str):
        clean_text = self.input_handler.clean_text(raw_text)
        parsed_info = self.parser.extract_info(clean_text)
        tone_data = self.tone_analyzer.analyze(clean_text)
        persona = self.persona_builder.build_persona(parsed_info, tone_data, clean_text)

        # Check memory for similar profiles
        similar_profiles = {}
        try:
            similar_profiles = self.memory.find_similar(clean_text, n_results=3)
        except Exception:
            similar_profiles = {}

        # Generate messages using local LLM
        messages = self.generator.generate_all(persona)

        # Store in memory
        profile_id = str(uuid.uuid4())
        try:
            self.memory.add_profile(profile_id, clean_text, persona)
        except Exception:
            # best-effort persistence; don't fail whole pipeline
            pass

        return {
            "persona": persona,
            "tone_analysis": tone_data,
            "messages": messages,
            "similar_profiles": similar_profiles
        }