from typing import Dict

class PersonaBuilder:
    @staticmethod
    def build_persona(parsed_info: Dict, tone_data: Dict, original_text: str) -> Dict:
        text_lower = original_text.lower() if original_text else ""
        seniority = "Mid-Level"
        if any(x in text_lower for x in ["founder", "ceo", "cto", "co-founder", "vp", "director"]):
            seniority = "Executive/Founder"
        elif any(x in text_lower for x in ["student", "intern"]):
            seniority = "Student/Junior"
        elif any(x in text_lower for x in ["senior","lead","principal"]):
            seniority = "Senior"

        industry = "General"
        if any(x in text_lower for x in ["marketing","brand","content","growth"]):
            industry = "Marketing"
        elif any(x in text_lower for x in ["ai","machine learning","ml","data","python","nlp"]):
            industry = "AI / Data"
        elif any(x in text_lower for x in ["finance","bank","invest","fintech"]):
            industry = "Fintech"

        return {
            "name": parsed_info.get("name") or "Prospect",
            "role_keywords": parsed_info.get("keywords", [])[:6],
            "company": parsed_info.get("orgs")[0] if parsed_info.get("orgs") else "their company",
            "seniority": seniority,
            "industry": industry,
            "communication_style": tone_data.get("tone","Professional/Formal"),
            "raw_text_snippet": (original_text or "")[:240]
        }