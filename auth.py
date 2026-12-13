"""Module 1: Authentication (Login, Register, Reset) & Health Profile Onboarding."""

from typing import Any, Dict

import streamlit as st

from services.supabase_client import (
    is_supabase_configured,
    reset_password,
    sign_in,
    sign_up,
    upsert_profile,
)


def calculate_bmi(weight_kg: float, height_cm: float) -> float:
    if height_cm <= 0 or weight_kg <= 0:
        return 0.0
    height_m = height_cm / 100.0
    return round(weight_kg / (height_m ** 2), 1)


def render_auth_page() -> None:
    """Render Login, Registration, and Password Reset tabs."""
    col_l, col_c, col_r = st.columns([1, 1.4, 1])
    with col_c:
        st.markdown(
            """
            <div style="text-align:center; padding: 1.4rem 0 1.15rem 0;">
                <div style="width:58px;height:58px;margin:0 auto .75rem;border-radius:19px;display:grid;place-items:center;color:#fff;font-size:1.8rem;font-weight:800;background:linear-gradient(135deg,#1685D8,#12A99A);box-shadow:0 10px 24px rgba(22,119,200,.2);">✚</div>
                <h1 style="color:#102A43;margin-bottom:.25rem;font-size:2.05rem;">HealthSphere AI</h1>
                <p style="color:#627D98;font-size:.95rem;margin:0;">Your personal health space, thoughtfully organized.</p>
                <p style="color:#8AA0B5;font-size:.75rem;letter-spacing:.12em;font-weight:700;margin-top:.65rem;">TRACK · ORGANIZE · UNDERSTAND</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if not is_supabase_configured():
            st.warning(
                "Local development mode: data is stored in a local SQLite file and may be lost. Use synthetic test data only. Configure Supabase before public deployment."
            )

        tab_login, tab_register, tab_reset = st.tabs(
            ["Sign In", "Create Account", "Reset Password"]
        )

        with tab_login:
            with st.form("login_form"):
                email = st.text_input("Email Address", placeholder="you@example.com")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Sign In", type="primary", use_container_width=True)
                if submitted:
                    if not email or not password:
                        st.error("Please enter both email and password.")
                    else:
                        res = sign_in(email, password)
                        if "error" in res:
                            st.error(res["error"])
                        else:
                            st.success("Signed in successfully!")
                            st.rerun()

        with tab_register:
            with st.form("register_form"):
                full_name = st.text_input("Full Name", placeholder="Alex Morgan")
                email = st.text_input("Email Address", placeholder="you@example.com")
                password = st.text_input("Password (min 6 chars)", type="password")
                submitted = st.form_submit_button("Create Account", type="primary", use_container_width=True)
                if submitted:
                    if not full_name or not email or len(password) < 6:
                        st.error("Please fill all fields (password at least 6 characters).")
                    else:
                        res = sign_up(email, password, full_name)
                        if "error" in res:
                            st.error(res["error"])
                        else:
                            st.success(
                                "Account created! If email confirmation is enabled in Supabase, "
                                "please verify your inbox before signing in."
                            )
                            if st.session_state.get("user"):
                                st.rerun()

        with tab_reset:
            with st.form("reset_form"):
                email = st.text_input("Account Email", placeholder="you@example.com")
                submitted = st.form_submit_button("Send Reset Link", use_container_width=True)
                if submitted:
                    if not email:
                        st.error("Please enter your email address.")
                    else:
                        res = reset_password(email)
                        if "error" in res:
                            st.error(res["error"])
                        else:
                            st.success("Password reset instructions sent to your email.")


def render_onboarding_or_profile(user: Dict[str, Any], profile: Dict[str, Any], is_onboarding: bool = False) -> None:
    """Render the Health Profile Onboarding / Edit Form with auto-calculated BMI."""
    if is_onboarding:
        st.title("Welcome to HealthSphere AI")
        st.caption("Complete your clinical health profile so we can personalize your dashboard and AI insights.")
    else:
        st.title("My Health Profile")
        st.caption("Keep your medical details and emergency contacts up to date.")

    with st.form("health_profile_form"):
        c1, c2, c3 = st.columns(3)
        with c1:
            full_name = st.text_input("Full Name", value=profile.get("full_name") or "")
            age = st.number_input("Age", min_value=0, max_value=120, value=int(profile.get("age") or 30))
        with c2:
            gender_opts = ["Prefer not to say", "Female", "Male", "Other"]
            curr_gender = profile.get("gender") or "Prefer not to say"
            gender = st.selectbox(
                "Gender",
                gender_opts,
                index=gender_opts.index(curr_gender) if curr_gender in gender_opts else 0,
            )
            blood_opts = ["Unknown", "A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
            curr_bg = profile.get("blood_group") or "Unknown"
            blood_group = st.selectbox(
                "Blood Group",
                blood_opts,
                index=blood_opts.index(curr_bg) if curr_bg in blood_opts else 0,
            )
        with c3:
            height_cm = st.number_input(
                "Height (cm)", min_value=50.0, max_value=250.0, value=float(profile.get("height_cm") or 170.0), step=0.5
            )
            weight_kg = st.number_input(
                "Weight (kg)", min_value=10.0, max_value=300.0, value=float(profile.get("weight_kg") or 70.0), step=0.5
            )

        bmi = calculate_bmi(weight_kg, height_cm)
        st.info(f"**Calculated BMI:** `{bmi}` kg/m²")

        allergies_str = st.text_input(
            "Allergies (comma-separated)",
            value=", ".join(profile.get("allergies") or []),
            placeholder="e.g., Penicillin, Peanuts, Latex",
        )
        conditions_str = st.text_input(
            "Chronic Conditions (comma-separated)",
            value=", ".join(profile.get("chronic_conditions") or []),
            placeholder="e.g., Hypertension, Type 2 Diabetes, Asthma",
        )

        st.subheader("Emergency Contact")
        ec1, ec2, ec3 = st.columns(3)
        with ec1:
            ec_name = st.text_input("Contact Name", value=profile.get("emergency_contact_name") or "")
        with ec2:
            ec_phone = st.text_input("Contact Phone", value=profile.get("emergency_contact_phone") or "")
        with ec3:
            ec_rel = st.text_input("Relationship", value=profile.get("emergency_contact_relation") or "")

        submitted = st.form_submit_button("Save Health Profile", type="primary", use_container_width=True)
        if submitted:
            payload = {
                "full_name": full_name.strip(),
                "age": int(age),
                "gender": gender,
                "blood_group": blood_group,
                "height_cm": float(height_cm),
                "weight_kg": float(weight_kg),
                "bmi": bmi,
                "allergies": [a.strip() for a in allergies_str.split(",") if a.strip()],
                "chronic_conditions": [c.strip() for c in conditions_str.split(",") if c.strip()],
                "emergency_contact_name": ec_name.strip(),
                "emergency_contact_phone": ec_phone.strip(),
                "emergency_contact_relation": ec_rel.strip(),
                "onboarding_completed": True,
            }
            updated = upsert_profile(user["id"], payload)
            st.session_state["profile"] = updated or payload
            st.success("Health profile saved!")
            st.rerun()
