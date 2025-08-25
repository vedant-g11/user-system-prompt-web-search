import os
import streamlit as st
from groq import Groq
from pydantic import BaseModel
from typing import List
import json

# --- Define structured response model ---
class RecipeResponse(BaseModel):
    summary: str
    steps: List[str]
    tips: List[str]

# --- Groq client ---
API_KEY = st.secrets["groq_api_key"]   # ✅ load key from secrets
client = Groq(api_key=API_KEY)

def run_chat(user_prompt, system_prompt=None):
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": user_prompt})

    res = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=messages,
        temperature=0.7,
    )

    raw_output = res.choices[0].message.content

    try:
        # Parse JSON from LLM and validate with Pydantic
        parsed = RecipeResponse(**json.loads(raw_output))
        return parsed
    except Exception as e:
        return {"error": str(e), "raw_output": raw_output}

# ---- Streamlit App ----
st.set_page_config(page_title="Motorsport Expert", page_icon="🏎️")

st.title("🏎️ Motorsport Expert Chat (Groq + Streamlit)")

system_prompt = """
You are a Motorsport expert with expert level of knowledge in Motorsports. 
Reply in valid JSON only:
{
  "summary": "...",
  "steps": ["..."],
  "tips": ["..."]
}
"""

user_input = st.text_area("Ask about Motorsports:", placeholder="E.g. I love LeMans, explain me the rules...")

if st.button("Ask Expert"):
    if user_input.strip():
        with st.spinner("Generating response..."):
            response = run_chat(user_input, system_prompt)
        
        if isinstance(response, RecipeResponse):
            st.subheader("📌 Summary")
            st.write(response.summary)

            st.subheader("📋 Steps")
            for step in response.steps:
                st.markdown(f"- {step}")

            st.subheader("💡 Tips")
            for tip in response.tips:
                st.markdown(f"✅ {tip}")
        else:
            st.error("⚠️ Failed to parse structured response")
            st.text_area("Raw Output", response["raw_output"], height=200)
            st.write("Error:", response["error"])
    else:
        st.warning("Please enter a question first.")
