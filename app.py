import os
from typing import Optional

import streamlit as st
from openai import OpenAI


OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")


def get_api_key() -> Optional[str]:
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        return api_key

    try:
        return st.secrets.get("OPENAI_API_KEY")
    except Exception:
        return None


st.set_page_config(
    page_title="AI Radiology Report Simplifier",
    page_icon="🩻",
    layout="centered",
)

st.title("🩻 AI Radiology Report Simplifier")

st.write("Convert complex radiology reports into patient-friendly explanations.")
st.warning("For educational purposes only. Not medical advice.")

report = st.text_area(
    "Paste radiology report",
    height=250,
    placeholder="""
Example:

CT Chest:
No focal consolidation.
Mild bibasal atelectatic changes.
No pleural effusion.
Cardiomediastinal silhouette within normal limits.
""",
)

if st.button("Simplify Report"):
    if not report.strip():
        st.error("Please paste a radiology report.")
    else:
        api_key = get_api_key()

        if not api_key:
            st.error(
                "Please set OPENAI_API_KEY in your environment variable or Streamlit secrets."
            )
            st.stop()

        client = OpenAI(api_key=api_key)

        with st.spinner("Simplifying report..."):
            try:
                response = client.chat.completions.create(
                    model=OPENAI_MODEL,
                    messages=[
                        {
                            "role": "system",
                            "content": (
                                "You explain radiology reports in concise, patient-friendly "
                                "language without giving medical advice."
                            ),
                        },
                        {
                            "role": "user",
                            "content": f"""
Simplify this radiology report into plain language for patients.

Radiology Report:
{report}

Format the response as:

# Radiology Summary

## Key Findings

## Plain Language Explanation

## Urgency Level

## Questions to Ask Your Doctor

Keep the explanation concise, accurate, and easy to understand.
""",
                        },
                    ],
                )
            except Exception as exc:
                st.error(f"OpenAI request failed: {exc}")
            else:
                st.markdown(response.choices[0].message.content)
