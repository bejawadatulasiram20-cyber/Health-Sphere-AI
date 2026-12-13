"""AI Health Assistant, Symptom Analyzer, Report Summarizer, and Medicine Lookup."""

import json
import os
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv

load_dotenv()

AI_PROVIDER = os.getenv("AI_PROVIDER", "gemini").lower()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

MEDICAL_SYSTEM_PROMPT = (
    "You are HealthSphere AI, a helpful, empathetic clinical health assistant. "
    "Provide clear, evidence-based general health information. "
    "Always consider the user's stated allergies and chronic conditions when giving general guidance. "
    "Never diagnose definitively or prescribe medications. "
    "Always remind the user to consult a licensed healthcare professional for medical decisions."
)


def _call_llm(system_prompt: str, user_prompt: str) -> str:
    """Call the configured LLM provider (Gemini or OpenAI) and return text."""
    if AI_PROVIDER == "openai" and OPENAI_API_KEY and "your-openai" not in OPENAI_API_KEY:
        from openai import OpenAI

        client = OpenAI(api_key=OPENAI_API_KEY)
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.3,
        )
        return resp.choices[0].message.content or ""

    if GEMINI_API_KEY and "your-gemini" not in GEMINI_API_KEY:
        import google.generativeai as genai

        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel(
            model_name="gemini-2.0-flash",
            system_instruction=system_prompt,
        )
        resp = model.generate_content(user_prompt)
        return resp.text or ""

    return (
        "⚠️ **AI API Key Not Configured:** Please set `GEMINI_API_KEY` or `OPENAI_API_KEY` "
        "in your `.env` file to enable live AI responses."
    )


def _format_profile_context(profile: Optional[Dict[str, Any]]) -> str:
    if not profile:
        return "No user health profile provided."
    allergies = ", ".join(profile.get("allergies") or []) or "None reported"
    conditions = ", ".join(profile.get("chronic_conditions") or []) or "None reported"
    return (
        f"Patient Profile: Age={profile.get('age', 'N/A')}, "
        f"Gender={profile.get('gender', 'N/A')}, "
        f"Blood Group={profile.get('blood_group', 'N/A')}, "
        f"Allergies=[{allergies}], Chronic Conditions=[{conditions}]."
    )


def chat_health_assistant(
    user_message: str,
    profile: Optional[Dict[str, Any]] = None,
    history: Optional[List[Dict[str, str]]] = None,
) -> str:
    """Profile-aware conversational health assistant."""
    context = _format_profile_context(profile)
    recent = ""
    if history:
        turns = [f"{m['role'].capitalize()}: {m['content']}" for m in history[-6:]]
        recent = "\nRecent Conversation:\n" + "\n".join(turns)

    prompt = f"{context}{recent}\n\nUser Question: {user_message}"
    return _call_llm(MEDICAL_SYSTEM_PROMPT, prompt)


def analyze_symptoms_and_recommend_doctor(
    symptoms_or_condition: str,
    profile: Optional[Dict[str, Any]] = None,
) -> Dict[str, str]:
    """Analyze symptoms/condition and recommend the exact medical specialist."""
    context = _format_profile_context(profile)
    prompt = (
        f"{context}\n\n"
        f"User Input (Symptoms or Condition): {symptoms_or_condition}\n\n"
        "Respond ONLY with valid JSON containing these exact keys:\n"
        '- "recommended_specialty": exact medical specialist (e.g., "Cardiologist", "Endocrinologist", "Dermatologist", "General Physician")\n'
        '- "urgency": one of "Routine", "Prompt (24-48h)", or "Urgent / Emergency"\n'
        '- "care_guidance": concise general care guidance and red-flag symptoms to watch for\n'
        '- "questions_for_doctor": 2-3 helpful questions the patient can ask their doctor'
    )
    raw = _call_llm(MEDICAL_SYSTEM_PROMPT, prompt)
    try:
        cleaned = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        data = json.loads(cleaned)
        return {
            "recommended_specialty": data.get("recommended_specialty", "General Physician"),
            "urgency": data.get("urgency", "Routine"),
            "care_guidance": data.get("care_guidance", raw),
            "questions_for_doctor": data.get("questions_for_doctor", ""),
        }
    except Exception:
        return {
            "recommended_specialty": "General Physician",
            "urgency": "Routine",
            "care_guidance": raw,
            "questions_for_doctor": "",
        }


def summarize_medical_report(report_text: str, report_title: str = "Medical Report") -> str:
    """Explain complex lab report terms in simple, patient-friendly language."""
    prompt = (
        f"Summarize the following medical report ('{report_title}') in plain, easy-to-understand language. "
        "Highlight any key values, what they generally measure, and suggest discussing abnormal values with a doctor.\n\n"
        f"Report Content:\n{report_text[:6000]}"
    )
    return _call_llm(MEDICAL_SYSTEM_PROMPT, prompt)


def lookup_medicine_ai(medicine_name: str) -> str:
    """Provide structured medicine information via AI when not in local database."""
    prompt = (
        f"Provide a structured, concise clinical overview for the medicine/tablet '{medicine_name}':\n"
        "1. **Active Ingredients**\n"
        "2. **Primary Uses**\n"
        "3. **Standard Dosage Guidelines** (note: follow doctor's prescription)\n"
        "4. **Common Side Effects**\n"
        "5. **Drug Interaction & Safety Warnings**"
    )
    return _call_llm(MEDICAL_SYSTEM_PROMPT, prompt)
