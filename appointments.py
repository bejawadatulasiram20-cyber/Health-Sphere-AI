"""Module 8: Appointment Manager."""

from datetime import date, time
from typing import Any, Dict

import streamlit as st

from services.supabase_client import (
    add_appointment,
    get_appointments,
    update_appointment,
)


def render_appointments(user: Dict[str, Any]) -> None:
    st.title("📅 Appointment Manager")
    st.caption("Book, reschedule, or cancel your doctor visits and track pre-visit notes.")

    user_id = user["id"]

    with st.expander("➕ Book New Appointment", expanded=False):
        with st.form("book_appt_form"):
            c1, c2 = st.columns(2)
            doctor_name = c1.text_input("Doctor Name", placeholder="e.g., Sarah Jenkins")
            specialty = c2.text_input("Specialty", placeholder="e.g., Cardiologist")
            clinic = st.text_input("Clinic / Hospital Location", placeholder="e.g., City Heart Center")
            d1, d2 = st.columns(2)
            appt_date = d1.date_input("Date", value=date.today())
            appt_time = d2.time_input("Time", value=time(10, 0))
            notes = st.text_area("Pre-Visit Notes", placeholder="Bring recent blood pressure log and CBC report.")

            if st.form_submit_button("Book Appointment", type="primary", use_container_width=True):
                if not doctor_name or not specialty:
                    st.error("Please enter doctor name and specialty.")
                else:
                    add_appointment(
                        user_id,
                        {
                            "doctor_name": doctor_name.strip(),
                            "specialty": specialty.strip(),
                            "clinic_location": clinic.strip(),
                            "appointment_date": appt_date.isoformat(),
                            "appointment_time": appt_time.strftime("%H:%M:%S"),
                            "status": "Scheduled",
                            "pre_visit_notes": notes.strip(),
                        },
                    )
                    st.success("Appointment booked!")
                    st.rerun()

    appts = get_appointments(user_id)
    if not appts:
        st.info("No appointments found. Book your first visit above.")
        return

    for a in appts:
        with st.container(border=True):
            c1, c2, c3 = st.columns([3, 1.2, 1.2])
            c1.markdown(
                f"**Dr. {a['doctor_name']}** ({a['specialty']}) — `{a['status']}`  \n"
                f"📅 {a['appointment_date']} at {str(a['appointment_time'])[:5]} · 📍 {a.get('clinic_location') or 'Clinic'}"
            )
            if a.get("pre_visit_notes"):
                c1.caption(f"Notes: {a['pre_visit_notes']}")

            if a["status"] == "Scheduled":
                if c2.button("✅ Complete", key=f"comp_{a['id']}", use_container_width=True):
                    update_appointment(a["id"], {"status": "Completed"})
                    st.rerun()
                if c3.button("❌ Cancel", key=f"canc_{a['id']}", use_container_width=True):
                    update_appointment(a["id"], {"status": "Cancelled"})
                    st.rerun()
