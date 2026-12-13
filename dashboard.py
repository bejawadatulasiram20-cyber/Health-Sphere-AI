"""Module 2: Main Health Dashboard."""

from datetime import date
from typing import Any, Dict

import streamlit as st

from services.supabase_client import (
    get_appointments,
    get_medication_logs,
    get_medications,
    get_vitals_logs,
    log_medication_dose,
)
from utils.styles import metric_card


def render_dashboard(user: Dict[str, Any], profile: Dict[str, Any]) -> None:
    """Render the main clinical health dashboard."""
    name = profile.get("full_name") or user.get("email", "there")
    st.markdown(
        f"""
        <div class="hs-hero">
            <h2>Welcome back, {name.split()[0]}</h2>
            <p>Your health overview, daily routines, and upcoming care — together in one place.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption("Your daily health snapshot · Use this space to organize information, not to make medical decisions.")

    user_id = user["id"]
    today = date.today()
    meds = get_medications(user_id, active_only=True)
    logs = get_medication_logs(user_id, today)
    vitals = get_vitals_logs(user_id, limit=1)
    appts = [
        a for a in get_appointments(user_id)
        if a.get("status") == "Scheduled" and a.get("appointment_date", "") >= today.isoformat()
    ]

    taken_keys = {(l["medication_id"], l["time_slot"]) for l in logs if l["status"] == "Taken"}
    total_doses = sum(len(m.get("time_of_day") or []) for m in meds)
    taken_doses = sum(
        1 for m in meds for slot in (m.get("time_of_day") or []) if (m["id"], slot) in taken_keys
    )

    # Top KPI Cards
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        bmi_val = profile.get("bmi") or "—"
        metric_card("BMI", f"{bmi_val}", "kg/m²", '<span class="hs-badge-normal">Profile</span>')
    with c2:
        if vitals:
            v = vitals[-1]
            bp_str = f"{v.get('systolic_bp', '—')}/{v.get('diastolic_bp', '—')}"
            hr_str = f"HR {v.get('heart_rate', '—')} bpm"
        else:
            bp_str, hr_str = "—/—", "No vitals yet"
        metric_card("Latest BP", bp_str, hr_str)
    with c3:
        pct = int((taken_doses / total_doses) * 100) if total_doses else 100
        badge = '<span class="hs-badge-normal">On Track</span>' if pct >= 80 else '<span class="hs-badge-borderline">Pending</span>'
        metric_card("Today's Meds", f"{taken_doses}/{total_doses}", f"{pct}% adherence", badge)
    with c4:
        metric_card("Upcoming Visits", str(len(appts)), "Scheduled appointments")

    # Quick Actions
    st.markdown("#### Quick Actions")
    qa1, qa2, qa3, qa4 = st.columns(4)
    if qa1.button("➕ Log Vitals", use_container_width=True):
        st.session_state["nav_page"] = "Vitals & Analysis"
        st.rerun()
    if qa2.button("🤖 Ask AI Assistant", use_container_width=True):
        st.session_state["nav_page"] = "AI Health Assistant"
        st.rerun()
    if qa3.button("📅 Book Appointment", use_container_width=True):
        st.session_state["nav_page"] = "Appointments"
        st.rerun()
    if qa4.button("📄 Upload Report", use_container_width=True):
        st.session_state["nav_page"] = "Medical Reports Vault"
        st.rerun()

    st.divider()

    col_left, col_right = st.columns([1.2, 1])

    # Today's Medication Schedule
    with col_left:
        st.subheader("Today's Medication Schedule")
        if not meds:
            st.info("No active medications. Add prescriptions in **Medicine Reminders**.")
        else:
            for m in meds:
                for slot in m.get("time_of_day") or ["Morning"]:
                    is_taken = (m["id"], slot) in taken_keys
                    label = f"**{m['name']}** ({m['dosage']}) — {slot} · _{m.get('meal_timing', 'After Food')}_"
                    checked = st.checkbox(label, value=is_taken, key=f"dash_{m['id']}_{slot}")
                    if checked != is_taken:
                        log_medication_dose(
                            user_id,
                            m["id"],
                            today,
                            slot,
                            status="Taken" if checked else "Skipped",
                        )
                        st.rerun()

    # Upcoming Appointments
    with col_right:
        st.subheader("Upcoming Appointments")
        if not appts:
            st.info("No upcoming appointments scheduled.")
        else:
            for a in appts[:4]:
                st.markdown(
                    f"""
                    <div class="hs-card" style="padding:0.9rem 1.1rem;">
                        <div style="font-weight:700; color:#0F172A;">Dr. {a['doctor_name']}
                            <span class="hs-badge-normal" style="margin-left:0.4rem;">{a['specialty']}</span>
                        </div>
                        <div style="font-size:0.85rem; color:#475569; margin-top:0.25rem;">
                            📅 {a['appointment_date']} at {str(a['appointment_time'])[:5]}
                            · 📍 {a.get('clinic_location') or 'Clinic'}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
