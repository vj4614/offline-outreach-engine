# modules/message_generator.py
from typing import Dict, List, Optional

def _summarize_similar(similar_results) -> List[str]:
    """
    Convert ChromaDB-style results into a list of short summary strings.
    Expect shape like: {'ids': [[id1,id2...]], 'documents': [[doc1,doc2...]], 'metadatas': [[m1,m2...]]}
    """
    summaries = []
    try:
        ids = similar_results.get("ids", [[]])[0]
        docs = similar_results.get("documents", [[]])[0]
        metas = similar_results.get("metadatas", [[]])[0]
        for i, _id in enumerate(ids):
            meta = metas[i] if i < len(metas) else {}
            # prefer meta fields if present
            company = meta.get("company") or meta.get("orgs") or "similar company"
            role = meta.get("seniority") or meta.get("role_keywords") or "similar role"
            snippet = (docs[i][:180] + "...") if i < len(docs) and docs[i] else ""
            summaries.append(f"{role} at {company}: {snippet}")
    except Exception:
        pass
    return summaries

class MessageGenerator:
    def __init__(self, llm_engine):
        self.llm = llm_engine

    def _build_context(self, persona: Dict, similar_profiles) -> str:
        # Basic persona context
        ctx = [
            f"Name: {persona.get('name')}",
            f"Company: {persona.get('company')}",
            f"Industry: {persona.get('industry')}",
            f"Seniority: {persona.get('seniority')}",
            f"Communication style: {persona.get('communication_style')}",
            f"Keywords: {', '.join(persona.get('role_keywords') or [])}"
        ]
        # Add memory context if available
        sim_summaries = _summarize_similar(similar_profiles) if similar_profiles else []
        if sim_summaries:
            ctx.append("Previously contacted / similar profiles:")
            for s in sim_summaries[:3]:
                ctx.append(f"- {s}")
        return "\n".join(ctx)

    def _email_prompt(self, persona: Dict, similar_profiles) -> str:
        context = self._build_context(persona, similar_profiles)
        prompt = f"""
You are an expert outreach writer. Use the context below to write a **personalized cold email**.

CONTEXT:
{context}

GOALS:
- Sound human and specific (mention role, company, interests).
- Match the person's detected communication style.
- Include a natural CTA: ask for a 15-minute call or a reply.
- If there are previous similar profiles mentioned, include a brief natural reference like "we recently helped [role] at [company]" only if it fits.

FORMAT:
SUBJECT: [short subject line]
BODY:
[write the email in 3 short paragraphs: intro, value, CTA]
"""
        return prompt.strip()

    def _linkedin_prompt(self, persona: Dict, similar_profiles) -> str:
        context = self._build_context(persona, similar_profiles)
        prompt = f"""
Write a LinkedIn connection request message (max 300 characters) using the following context:

{context}

Instructions:
- Be concise and professional or casual depending on the communication style.
- Mention one keyword or project from their profile.
- CTA: propose a short chat or ask for permission to share a one-pager.
"""
        return prompt.strip()

    def _whatsapp_prompt(self, persona: Dict, similar_profiles) -> str:
        # WhatsApp: short, friendly
        context = self._build_context(persona, similar_profiles)
        prompt = f"""
Write a short WhatsApp message (<=220 chars) following this context:
{context}
Tone: Friendly and conversational (use 1 emoji only if their tone allows emojis).
CTA: quick reply or "open to a 10-min chat?"
"""
        return prompt.strip()

    def _sms_prompt(self, persona: Dict, similar_profiles) -> str:
        # SMS: very brief
        return f"Write a short SMS (<=160 chars) to {persona.get('name')}. Be direct, polite, CTA: reply 'Yes' to schedule a 10-min call."

    def _instagram_prompt(self, persona: Dict, similar_profiles) -> str:
        context = self._build_context(persona, similar_profiles)
        prompt = f"""
Write an Instagram DM (<=400 chars) for {persona.get('name')} based on:
{context}
Tone: informal if persona is casual, otherwise friendly professional.
CTA: ask to continue the conversation or check a link.
"""
        return prompt.strip()

    def generate_all(self, persona: Dict, similar_profiles=None) -> Dict:
        # Build channel-specific prompts and call the offline LLM
        email_p = self._email_prompt(persona, similar_profiles)
        linkedin_p = self._linkedin_prompt(persona, similar_profiles)
        whatsapp_p = self._whatsapp_prompt(persona, similar_profiles)
        sms_p = self._sms_prompt(persona, similar_profiles)
        instagram_p = self._instagram_prompt(persona, similar_profiles)

        email = self.llm.generate(email_p)
        linkedin = self.llm.generate(linkedin_p)
        whatsapp = self.llm.generate(whatsapp_p)
        sms = self.llm.generate(sms_p)
        instagram = self.llm.generate(instagram_p)

        return {
            "email": email,
            "linkedin": linkedin,
            "whatsapp": whatsapp,
            "sms": sms,
            "instagram": instagram
        }
