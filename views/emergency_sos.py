"""Module 9: Emergency Assistant (SOS Mode)."""

from typing import Any, Dict

import streamlit as st

from services.supabase_client import get_medications


def render_emergency_sos(user: Dict[str, Any], profile: Dict[str, Any]) -> None:
    st.markdown(
        """
        <div class="hs-sos-banner">
            <h2 style="margin:0; color:#FFFFFF;">🚨 EMERGENCY SOS MODE</h2>
            <p style="margin:0.35rem 0 0 0; color:#FEE2E2; font-size:0.95rem;">
                Critical medical summary formatted for paramedics & first responders.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns(2)
    with c1:
        st.markdown(
            f"""
            <div class="hs-sos-card">
                <div style="font-size:0.8rem; font-weight:700; color:#991B1B; text-transform:uppercase;">Patient Identity & Blood Group</div>
                <div style="font-size:1.4rem; font-weight:800; color:#7F1D1D; margin:0.3rem 0;">
                    {profile.get('full_name') or user.get('email', 'Patient')} · Blood Group: {profile.get('blood_group') or 'Unknown'}
                </div>
                <div style="font-size:0.95rem; color:#7F1D1D;">
                    Age: {profile.get('age', 'N/A')} · Gender: {profile.get('gender', 'N/A')}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        allergies = ", ".join(profile.get("allergies") or []) or "None reported"
        conditions = ", ".join(profile.get("chronic_conditions") or []) or "None reported"
        st.markdown(
            f"""
            <div class="hs-sos-card">
                <div style="font-size:0.8rem; font-weight:700; color:#991B1B; text-transform:uppercase;">Allergies & Chronic Conditions</div>
                <p style="margin:0.35rem 0; color:#7F1D1D;"><strong>Allergies:</strong> {allergies}</p>
                <p style="margin:0; color:#7F1D1D;"><strong>Conditions:</strong> {conditions}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c2:
        ec_name = profile.get("emergency_contact_name") or "Not set"
        ec_phone = profile.get("emergency_contact_phone") or "Not set"
        ec_rel = profile.get("emergency_contact_relation") or ""
        st.markdown(
            f"""
            <div class="hs-sos-card">
                <div style="font-size:0.8rem; font-weight:700; color:#991B1B; text-transform:uppercase;">Emergency Contact</div>
                <div style="font-size:1.2rem; font-weight:700; color:#7F1D1D; margin:0.3rem 0;">
                    {ec_name} ({ec_rel})
                </div>
                <div style="font-size:1.1rem; font-weight:700; color:#DC2626;">📞 {ec_phone}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("#### Quick-Dial Emergency Services")
        q1, q2, q3 = st.columns(3)
        q1.link_button("🚑 911 (US)", "tel:911", use_container_width=True)
        q2.link_button("🚑 112 (EU/IN)", "tel:112", use_container_width=True)
        q3.link_button("🚑 999 (UK)", "tel:999", use_container_width=True)

    meds = get_medications(user["id"], active_only=True)
    med_list = ", ".join(f"{m['name']} ({m['dosage']})" for m in meds) or "No active medications recorded"
    st.info(f"**Current Medications:** {med_list}")

    st.subheader("First-Aid Quick-Reference Guides")
    with st.expander("🫀 CPR (Cardiopulmonary Resuscitation)"):
        st.markdown(
            "1. Check responsiveness and breathing; call emergency services immediately.\n"
            "2. Place hands on the center of the chest.\n"
            "3. Push hard and fast: **100–120 compressions per minute**, ~2 inches (5 cm) deep.\n"
            "4. Continue until help arrives or an AED is ready."
        )
    with st.expander("😮‍💨 Choking (Heimlich Maneuver)"):
        st.markdown(
            "1. Stand behind the person and wrap your arms around their waist.\n"
            "2. Make a fist just above the navel, grasp it with your other hand.\n"
            "3. Deliver quick, upward abdominal thrusts until the airway clears."
        )
    with st.expander("🐝 Severe Allergic Reaction (Anaphylaxis)"):
        st.markdown(
            "1. Call emergency services immediately.\n"
            "2. Use an **epinephrine auto-injector (EpiPen)** into the outer mid-thigh if available.\n"
            "3. Have the person lie flat with legs elevated (unless breathing is difficult)."
        )
