# app.py
import streamlit as st
from pipeline import OutreachPipeline

st.set_page_config(page_title="Offline Cold Outreach Engine", layout="wide")

@st.cache_resource
def get_pipeline(model_name="mistral"):
    return OutreachPipeline(model_name=model_name)

st.title("🚀 Offline Hyper-Personalized Outreach Engine (Offline)")
st.markdown("Paste a LinkedIn 'About' / profile snippet OR enter a public LinkedIn profile URL. System will attempt a best-effort fetch. Always paste text as fallback.")

with st.sidebar:
    st.header("⚙️ System Settings")
    model_name = st.text_input("Local model name (Ollama)", value="mistral")
    st.markdown("Make sure Ollama is running and the model is pulled.")
    st.caption("Start Ollama with `ollama serve` and `ollama pull <model>`")

pipeline = get_pipeline(model_name)

st.subheader("1. Target Profile")
linkedin_url = st.text_input("Optional: Public LinkedIn profile URL (https://...)", "")
raw_text = st.text_area("Paste profile text (LinkedIn About / Bio / Summary) — fallback if URL can't be fetched:", height=260)
generate_btn = st.button("Generate Outreach Strategy")

if generate_btn:
    if not raw_text and not linkedin_url:
        st.error("Please paste a profile snippet or provide a LinkedIn URL.")
    else:
        with st.spinner("Analyzing profile and generating messages..."):
            try:
                pipeline.llm.model = model_name
                results = pipeline.run(raw_text=raw_text, linkedin_url=linkedin_url)
            except Exception as e:
                st.error(f"Pipeline error: {e}")
                st.info("Check that Ollama is running (`ollama serve`) and the model is pulled (`ollama pull <model>`).")
                raise

        persona = results.get("persona", {})
        messages = results.get("messages", {})
        tone = results.get("tone_analysis", {})
        similar = results.get("similar_profiles", {})
        used_fetched = results.get("used_fetched_text", False)

        st.success("Analysis Complete!")

        meta_col1, meta_col2, meta_col3 = st.columns(3)
        with meta_col1:
            st.markdown("### 👤 Persona Inferred")
            st.write(f"**Name:** {persona.get('name','Prospect')}")
            st.write(f"**Company:** {persona.get('company','-')}")
            st.write(f"**Seniority:** {persona.get('seniority','-')}")
            st.write(f"**Industry:** {persona.get('industry','-')}")

        with meta_col2:
            st.markdown("### 🎭 Tone & Language")
            st.write(f"**Style:** {tone.get('tone','-')}")
            st.write(f"**Emoji Usage:** {tone.get('emoji_usage',False)}")
            st.write(f"**Complexity:** {tone.get('complexity','-')}")
            st.write(f"**Language Hint:** {tone.get('language_hint','unknown')}")

        with meta_col3:
            st.markdown("### 🧠 Memory Bank")
            if isinstance(similar, dict) and similar.get('ids'):
                ids = similar.get('ids')[0]
                if ids:
                    st.info(f"Found {len(ids)} similar previous profiles in local DB.")
                    # show small preview of docs if present
                    docs = similar.get('documents', [[]])[0]
                    for i, d in enumerate(docs[:3]):
                        st.caption(f"Similar[{i+1}]: {d[:180]}{'...' if len(d)>180 else ''}")
                else:
                    st.write("No similar profiles found yet.")
            else:
                st.write("No memory data available.")

        if used_fetched:
            st.warning("Profile text was fetched from the provided LinkedIn URL (best-effort). If content looks wrong, paste the 'About' text manually.")

        st.divider()
        st.subheader("2. Generated Messages")
        tab1, tab2, tab3, tab4, tab5 = st.tabs(["📧 Cold Email", "💬 LinkedIn DM", "📱 WhatsApp", "✉️ SMS", "📸 Instagram DM"])

        with tab1:
            st.markdown(messages.get("email","No email generated."))
            st.button("Copy Email", key="copy_email")
        with tab2:
            st.markdown(messages.get("linkedin","No LinkedIn message generated."))
        with tab3:
            st.markdown(messages.get("whatsapp","No WhatsApp message generated."))
        with tab4:
            st.markdown(messages.get("sms","No SMS generated."))
        with tab5:
            st.markdown(messages.get("instagram","No Instagram DM generated."))

        st.markdown("---")
        st.caption("Built with Ollama (local), Streamlit, spaCy, SentenceTransformers and a local memory store. Offline-first.")
