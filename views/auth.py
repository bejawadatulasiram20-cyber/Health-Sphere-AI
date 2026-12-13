
"""Authentication and health profile onboarding."""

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
    return round(weight_kg / ((height_cm / 100) ** 2), 1)


def render_auth_page() -> None:
    """Modern illustrated HealthSphere authentication page."""

    left, right = st.columns([1.1, 1], gap="large")

    with left:
        st.markdown("""
        <style>
        .block-container {max-width:1250px;padding-top:2rem}
        .hs-login-hero {
            min-height:620px; position:relative; overflow:hidden;
            border-radius:28px; padding:38px;
            background:linear-gradient(145deg,#073F69,#087FA0 60%,#12A99A);
            color:white; box-shadow:0 20px 55px #0b5c8b25;
        }
        .hs-brand {font-size:21px;font-weight:800;color:white}
        .hs-brand span {color:#A9F0DC}
        .hs-kicker {margin-top:75px;color:#A9F0DC;
            letter-spacing:3px;font-size:11px;font-weight:800}
        .hs-login-hero h1 {color:white;font-size:39px;
            line-height:1.15;margin-top:15px;letter-spacing:-1.5px}
        .hs-login-hero p {color:#E0F4F8;font-size:15px;line-height:1.8}
        .hs-art {width:100%;max-width:490px;margin:30px auto 0;display:block}
        .hs-footer {position:absolute;bottom:25px;left:38px;
            font-size:11px;letter-spacing:2px;color:#D8F4F0;font-weight:700}
        .hs-auth-heading {padding:30px 0 20px}
        .hs-auth-heading small {color:#119A91;letter-spacing:2px;font-weight:800}
        .hs-auth-heading h2 {font-size:34px;color:#102A43;margin:8px 0}
        .hs-auth-heading p {color:#627D98}
        @media(max-width:750px) {
            .hs-login-hero {min-height:470px;padding:25px}
            .hs-kicker {margin-top:40px}
            .hs-login-hero h1 {font-size:30px}
            .hs-footer {left:25px}
        }
        </style>

        <div class="hs-login-hero">
          <div class="hs-brand">✚ HealthSphere <span>AI</span></div>
          <div class="hs-kicker">YOUR HEALTH, IN HARMONY</div>
          <h1>A clearer view of your health journey.</h1>
          <p>Bring your health information, routines and everyday wellness tools together in one thoughtful space.</p>

          <svg class="hs-art" viewBox="0 0 500 300"
               xmlns="http://www.w3.org/2000/svg">
            <rect x="15" y="35" width="190" height="220" rx="20"
                  fill="white" opacity=".96"/>
            <rect x="35" y="55" width="145" height="12" rx="6"
                  fill="#DCEEF7"/>
            <rect x="35" y="82" width="100" height="8" rx="4"
                  fill="#EAF3F8"/>
            <rect x="35" y="110" width="145" height="95" rx="12"
                  fill="#EFF8FC"/>
            <path d="M48 180 L80 155 L108 169 L145 125 L168 143"
                  stroke="#119B91" stroke-width="5"
                  fill="none" stroke-linecap="round"/>
            <rect x="35" y="220" width="145" height="15" rx="7"
                  fill="#DFF3EE"/>
            <circle cx="340" cy="75" r="48" fill="#FFFFFF" opacity=".18"/>
            <circle cx="340" cy="75" r="30" fill="#FFFFFF" opacity=".3"/>
            <path d="M340 56V94M321 75H359"
                  stroke="white" stroke-width="8" stroke-linecap="round"/>
            <path d="M255 270 C255 205 280 170 330 170
                     C380 170 405 205 405 270Z" fill="#07547B"/>
            <path d="M290 176 C290 143 305 120 330 120
                     C355 120 370 143 370 176
                     C370 205 355 225 330 225
                     C305 225 290 205 290 176Z" fill="#D99A78"/>
            <path d="M287 172 C278 125 305 105 335 108
                     C366 110 379 133 369 171
                     C358 151 344 145 329 145
                     C316 158 301 166 287 172Z" fill="#19445F"/>
            <path d="M310 185 Q330 202 350 185"
                  stroke="#A75D51" stroke-width="3" fill="none"/>
            <path d="M330 225 L330 268"
                  stroke="#12A99A" stroke-width="5"/>
            <circle cx="445" cy="210" r="18" fill="#A9F0DC"/>
            <path d="M437 210L443 216L454 203"
                  stroke="#087F72" stroke-width="4"
                  fill="none" stroke-linecap="round"/>
          </svg>
          <div class="hs-footer">TRACK &nbsp; • &nbsp; ORGANIZE &nbsp; • &nbsp; UNDERSTAND</div>
        </div>
        """, unsafe_allow_html=True)

    with right:
        st.markdown("""
        <div class="hs-auth-heading">
          <small>WELCOME TO HEALTHSPHERE</small>
          <h2>Your health space.</h2>
          <p>Sign in or create an account to continue.</p>
        </div>
        """, unsafe_allow_html=True)

        if not is_supabase_configured():
            st.warning("Configure Supabase before public deployment. Use test data only.")

        tab_login, tab_register, tab_reset = st.tabs(
            ["Sign In", "Create Account", "Reset Password"]
        )

        with tab_login:
            with st.form("login_form"):
                email = st.text_input("Email Address", placeholder="you@example.com")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button(
                    "Sign In", type="primary", use_container_width=True
                )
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
                full_name = st.text_input("Full Name")
                email = st.text_input("Email Address", placeholder="you@example.com")
                password = st.text_input("Password (min 6 chars)", type="password")
                submitted = st.form_submit_button(
                    "Create Account", type="primary", use_container_width=True
                )
                if submitted:
                    if not full_name or not email or len(password) < 6:
                        st.error("Fill all fields. Password must have at least 6 characters.")
                    else:
                        res = sign_up(email, password, full_name)
                        if "error" in res:
                            st.error(res["error"])
                        else:
                            st.success(
                                "Account created! Check your inbox if email confirmation is enabled."
                            )
                            if st.session_state.get("user"):
                                st.rerun()

        with tab_reset:
            with st.form("reset_form"):
                email = st.text_input("Account Email")
                submitted = st.form_submit_button(
                    "Send Reset Link", use_container_width=True
                )
                if submitted:
                    if not email:
                        st.error("Please enter your email address.")
                    else:
                        res = reset_password(email)
                        if "error" in res:
                            st.error(res["error"])
                        else:
                            st.success("Password reset instructions sent to your email.")


def render_onboarding_or_profile(
    user: Dict[str, Any],
    profile: Dict[str, Any],
    is_onboarding: bool = False,
) -> None:
    """Render health profile onboarding and editing."""

    if is_onboarding:
        st.title("Welcome to HealthSphere AI")
        st.caption("Complete your health profile.")
    else:
        st.title("My Health Profile")
        st.caption("Keep your profile updated.")

    with st.form("health_profile_form"):
        c1, c2, c3 = st.columns(3)

        with c1:
            full_name = st.text_input(
                "Full Name", value=profile.get("full_name") or ""
            )
            age = st.number_input(
                "Age", min_value=0, max_value=120,
                value=int(profile.get("age") or 30)
            )

        with c2:
            gender_opts = ["Prefer not to say", "Female", "Male", "Other"]
            curr_gender = profile.get("gender") or "Prefer not to say"
            gender = st.selectbox(
                "Gender", gender_opts,
                index=gender_opts.index(curr_gender)
                if curr_gender in gender_opts else 0
            )

            blood_opts = [
                "Unknown", "A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"
            ]
            curr_bg = profile.get("blood_group") or "Unknown"
            blood_group = st.selectbox(
                "Blood Group", blood_opts,
                index=blood_opts.index(curr_bg)
                if curr_bg in blood_opts else 0
            )

        with c3:
            height_cm = st.number_input(
                "Height (cm)", min_value=50.0, max_value=250.0,
                value=float(profile.get("height_cm") or 170.0), step=0.5
            )
            weight_kg = st.number_input(
                "Weight (kg)", min_value=10.0, max_value=300.0,
                value=float(profile.get("weight_kg") or 70.0), step=0.5
            )

        bmi = calculate_bmi(weight_kg, height_cm)
        st.info(f"Calculated BMI: {bmi} kg/m²")

        allergies_str = st.text_input(
            "Allergies (comma-separated)",
            value=", ".join(profile.get("allergies") or [])
        )
        conditions_str = st.text_input(
            "Chronic Conditions (comma-separated)",
            value=", ".join(profile.get("chronic_conditions") or [])
        )

        st.subheader("Emergency Contact")
        ec1, ec2, ec3 = st.columns(3)

        with ec1:
            ec_name = st.text_input(
                "Contact Name",
                value=profile.get("emergency_contact_name") or ""
            )
        with ec2:
            ec_phone = st.text_input(
                "Contact Phone",
                value=profile.get("emergency_contact_phone") or ""
            )
        with ec3:
            ec_rel = st.text_input(
                "Relationship",
                value=profile.get("emergency_contact_relation") or ""
            )

        submitted = st.form_submit_button(
            "Save Health Profile", type="primary", use_container_width=True
        )

        if submitted:
            payload = {
                "full_name": full_name.strip(),
                "age": int(age),
                "gender": gender,
                "blood_group": blood_group,
                "height_cm": float(height_cm),
                "weight_kg": float(weight_kg),
                "bmi": bmi,
                "allergies": [
                    a.strip() for a in allergies_str.split(",") if a.strip()
                ],
                "chronic_conditions": [
                    c.strip() for c in conditions_str.split(",") if c.strip()
                ],
                "emergency_contact_name": ec_name.strip(),
                "emergency_contact_phone": ec_phone.strip(),
                "emergency_contact_relation": ec_rel.strip(),
                "onboarding_completed": True,
            }

            updated = upsert_profile(user["id"], payload)
            st.session_state["profile"] = updated or payload
            st.success("Health profile saved!")
            st.rerun()
