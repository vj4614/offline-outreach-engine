from typing import Dict

class MessageGenerator:
    def __init__(self, llm_engine):
        self.llm = llm_engine

    def _email_prompt(self, persona: Dict) -> str:
        subject = f"Quick chat about {persona.get('industry')} at {persona.get('company')}"
        body = f\"\"\"You are an expert outreach writer. Write a concise cold email to {persona.get('name')}.
Context:
- Role: {persona.get('seniority')}
- Company: {persona.get('company')}
- Interests/keywords: {', '.join(persona.get('role_keywords') or [])}

Tone: {persona.get('communication_style')}

Instructions:
- Keep subject short and actionable.
- Body: 3 short paragraphs (intro, value, CTA).
- CTA: ask for a 15-minute call or a reply.
Output Format:
SUBJECT: {subject}

{{
body
}}
\"\"\"
        return body

    def _linkedin_prompt(self, persona: Dict) -> str:
        return f\"Write a LinkedIn connection request (<=300 chars) to {persona.get('name')}. Mention {persona.get('role_keywords')[0] if persona.get('role_keywords') else 'their work'}. Keep tone {persona.get('communication_style')}.\"

    def _whatsapp_prompt(self, persona: Dict) -> str:
        return f\"Write a short WhatsApp follow-up to {persona.get('name')} (<=220 chars). Friendly tone, 1 emoji allowed. CTA: quick reply or link to calendar.\"

    def generate_all(self, persona: Dict) -> Dict:
        email_p = self._email_prompt(persona)
        linkedin_p = self._linkedin_prompt(persona)
        whatsapp_p = self._whatsapp_prompt(persona)
        email = self.llm.generate(email_p)
        linkedin = self.llm.generate(linkedin_p)
        whatsapp = self.llm.generate(whatsapp_p)
        return {"email": email, "linkedin": linkedin, "whatsapp": whatsapp}