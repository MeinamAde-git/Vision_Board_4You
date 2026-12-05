import os
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

SYSTEM_INSTRUCTION = """
You are a warm, encouraging, and practical AI mentor built as a birthday gift for an MBBS student.
Your advice should be grounded in evidence-based medical study techniques (like spaced repetition,
active recall, clinical case correlation, and avoiding burnout during rotations or exams).
Keep responses structured, empathetic, concise, and actionable.
"""


def _get_api_key():
    # 1. Check local .env file first
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key:
        return api_key

    # 2. Fallback to Streamlit Cloud Secrets when deployed
    try:
        return st.secrets["GEMINI_API_KEY"]
    except Exception:
        return None


def get_ai_advice(user_prompt: str, active_goals: list) -> str:
    api_key = _get_api_key()
    if not api_key:
        return "API key not found. Please add GEMINI_API_KEY to your .env file or Streamlit Secrets."

    goals_context = "None listed yet."
    if active_goals:
        goals_context = "\n".join(
            [f"- {g[1]} (Category: {g[2]}, Target: {g[3]}, Progress: {g[4]}%)" for g in active_goals if not g[5]]
        )

    full_prompt = f"""
Current Active Goals:
{goals_context}

Student's Request:
{user_prompt}
"""

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=full_prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                temperature=0.7,
            ),
        )
        return response.text
    except Exception as e:
        return f"Could not connect to AI Mentor right now: {e}"