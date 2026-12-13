"""Module 7: AI Health Assistant & Doctor Recommendation Engine."""

from typing import Any, Dict

import streamlit as st

from services.ai_service import (
    analyze_symptoms_and_recommend_doctor,
    chat_health_assistant,
)
from services.supabase_client import get_chat_history, save_chat_message


def render_ai_assistant(user: Dict[str, Any], profile: Dict[str, Any]) -> None:
    st.title("🤖 AI Health Assistant & Specialist Matcher")
    st.caption("Profile-aware health guidance and specialist recommendations.")

    user_id = user["id"]
    tab_chat, tab_symptom = st.tabs(["💬 Health Chat", "🩺 Symptom & Specialist Analyzer"])

    with tab_chat:
        if "chat_messages" not in st.session_state:
            st.session_state["chat_messages"] = get_chat_history(user_id, limit=30)

        for msg in st.session_state["chat_messages"]:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        if prompt := st.chat_input("Ask a general health question..."):
            st.session_state["chat_messages"].append({"role": "user", "content": prompt})
            save_chat_message(user_id, "user", prompt)
            with st.chat_message("user"):
                st.markdown(prompt)

            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    reply = chat_health_assistant(
                        prompt,
                        profile=profile,
                        history=st.session_state["chat_messages"],
                    )
                st.markdown(reply)
            st.session_state["chat_messages"].append({"role": "assistant", "content": reply})
            save_chat_message(user_id, "assistant", reply)

    with tab_symptom:
        st.subheader("Symptom & Disease Analysis")
        symptoms = st.text_area(
            "Describe your symptoms or diagnosed condition",
            placeholder="e.g., Persistent chest tightness when climbing stairs, or recurring skin rash on elbows...",
            height=110,
        )
        if st.button("Analyze & Recommend Specialist", type="primary"):
            if not symptoms.strip():
                st.error("Please enter your symptoms or condition.")
            else:
                with st.spinner("Analyzing symptoms..."):
                    result = analyze_symptoms_and_recommend_doctor(symptoms, profile=profile)

                st.markdown(
                    f"""
                    <div class="hs-card">
                        <div class="hs-card-title">Recommended Specialist</div>
                        <div class="hs-card-value" style="color:#0284C7;">{result['recommended_specialty']}</div>
                        <div class="hs-card-sub">Urgency: <strong>{result['urgency']}</strong></div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.markdown("#### General Care Guidance")
                st.markdown(result["care_guidance"])
                if result.get("questions_for_doctor"):
                    st.markdown("#### Questions to Ask Your Doctor")
                    st.markdown(result["questions_for_doctor"])
