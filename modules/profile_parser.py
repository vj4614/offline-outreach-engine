import spacy
from typing import Dict

nlp = spacy.load("en_core_web_sm")

class ProfileParser:
    @staticmethod
    def extract_info(text: str) -> Dict:
        doc = nlp(text)
        info = {
            "name": None,
            "orgs": [],
            "keywords": []
        }
        # Named entities
        for ent in doc.ents:
            if ent.label_ == "PERSON" and not info["name"]:
                info["name"] = ent.text
            if ent.label_ in ("ORG","COMPANY"):
                if ent.text not in info["orgs"]:
                    info["orgs"].append(ent.text)
        # Simple noun chunk extraction for keywords (short chunks)
        keywords = [chunk.text.lower().strip() for chunk in doc.noun_chunks if 1 <= len(chunk.text.split()) <= 3]
        # Keep unique and short
        seen = set()
        filtered = []
        for k in keywords:
            if k not in seen and len(filtered) < 12:
                seen.add(k)
                filtered.append(k)
        info["keywords"] = filtered
        if not info["name"]:
            info["name"] = "Prospect"
        return info