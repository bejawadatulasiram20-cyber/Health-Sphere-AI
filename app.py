"""HealthSphere AI - Main Streamlit Application Entry Point."""

import html
import os

import streamlit as st

from services.supabase_client import get_profile, is_supabase_configured, sign_out
from utils.styles import inject_clinical_css, render_disclaimer
from views.ai_assistant import render_ai_assistant
from views.appointments import render_appointments
from views.auth import render_auth_page, render_onboarding_or_profile
from views.dashboard import render_dashboard
from views.emergency_sos import render_emergency_sos
from views.med_reminders import render_med_reminders
from views.medicine_hub import render_medicine_hub
from views.reports_vault import render_reports_vault
from views.vitals_tracker import render_vitals_tracker

st.set_page_config(
    page_title="HealthSphere AI",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_clinical_css()

NAV_ITEMS = [
    ("Dashboard", "🏠"),
    ("Medicine Hub", "💊"),
    ("Medicine Reminders", "⏰"),
    ("Vitals & Analysis", "📊"),
    ("Medical Reports Vault", "📁"),
    ("AI Health Assistant", "🤖"),
    ("Appointments", "📅"),
    ("My Health Profile", "👤"),
]


def main() -> None:
    # Render's filesystem is ephemeral. Require Supabase in production so accounts,
    # profiles, logs, and report metadata are not silently stored in a disposable DB.
    is_production = bool(os.getenv("RENDER_EXTERNAL_URL") or os.getenv("RENDER", "").lower() == "true")
    if is_production and not is_supabase_configured():
        st.error("HealthSphere is not configured yet. Add SUPABASE_URL and SUPABASE_KEY in the Render Environment settings, then redeploy.")
        st.info("Run the SQL setup in supabase/schema.sql in your Supabase project before using the application.")
        st.stop()

    user = st.session_state.get("user")
    if not user:
        render_auth_page()
        return

    if "profile" not in st.session_state or st.session_state["profile"] is None:
        st.session_state["profile"] = get_profile(user["id"]) or {}

    profile = st.session_state["profile"]

    if not profile.get("onboarding_completed"):
        render_disclaimer()
        render_onboarding_or_profile(user, profile, is_onboarding=True)
        return

    if "nav_page" not in st.session_state:
        st.session_state["nav_page"] = "Dashboard"

    # Persistent Sidebar
    with st.sidebar:
        full_name = profile.get("full_name") or user.get("email", "User")
        blood_group = profile.get("blood_group") or "—"
        bmi = profile.get("bmi") or "—"
        st.markdown(
            f"""
            <div class="hs-brand">
                <div class="hs-brand-mark">✚</div>
                <div><div class="hs-brand-name">HealthSphere AI</div><div class="hs-brand-tag">PERSONAL HEALTH SPACE</div></div>
            </div>
            <div style="padding:.2rem .2rem .9rem;">
                <div style="font-size:.95rem;font-weight:750;color:#102A43;">{html.escape(str(full_name))}</div>
                <div style="font-size:.78rem;color:#627D98;margin-top:.2rem;">Blood: {html.escape(str(blood_group))} · BMI: {html.escape(str(bmi))}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Prominent Always-Accessible SOS Button
        if st.button("🚨 SOS / EMERGENCY", type="primary", use_container_width=True):
            st.session_state["nav_page"] = "Emergency SOS"
            st.rerun()

        st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)

        for label, icon in NAV_ITEMS:
            is_active = st.session_state["nav_page"] == label
            if st.button(
                f"{icon} {label}",
                key=f"nav_{label}",
                use_container_width=True,
                type="secondary" if not is_active else "primary",
            ):
                st.session_state["nav_page"] = label
                st.rerun()

        st.divider()
        if st.button("Sign Out", use_container_width=True):
            sign_out()
            st.rerun()

    # Main Content Area
    render_disclaimer()
    page = st.session_state["nav_page"]

    if page == "Emergency SOS":
        render_emergency_sos(user, profile)
    elif page == "Dashboard":
        render_dashboard(user, profile)
    elif page == "Medicine Hub":
        render_medicine_hub()
    elif page == "Medicine Reminders":
        render_med_reminders(user)
    elif page == "Vitals & Analysis":
        render_vitals_tracker(user)
    elif page == "Medical Reports Vault":
        render_reports_vault(user)
    elif page == "AI Health Assistant":
        render_ai_assistant(user, profile)
    elif page == "Appointments":
        render_appointments(user)
    elif page == "My Health Profile":
        render_onboarding_or_profile(user, profile, is_onboarding=False)


if __name__ == "__main__":
    main()
