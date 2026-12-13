"""Module 4: Medicine Reminder System & Daily Adherence Timeline."""

from datetime import date
from typing import Any, Dict

import streamlit as st

from services.supabase_client import (
    add_medication,
    delete_medication,
    get_medication_logs,
    get_medications,
    log_medication_dose,
)


def render_med_reminders(user: Dict[str, Any]) -> None:
    st.title("⏰ Medicine Reminder System")
    st.caption("Manage your prescriptions and track Morning, Afternoon, and Night doses.")

    user_id = user["id"]
    today = date.today()

    with st.expander("➕ Add New Prescription", expanded=False):
        with st.form("add_med_form"):
            c1, c2 = st.columns(2)
            with c1:
                name = st.text_input("Medicine Name", placeholder="e.g., Metformin")
                dosage = st.text_input("Dosage", placeholder="e.g., 500mg")
                frequency = st.selectbox(
                    "Frequency",
                    ["Once Daily", "Twice Daily", "Three Times Daily", "As Needed"],
                )
            with c2:
                time_of_day = st.multiselect(
                    "Time of Day",
                    ["Morning", "Afternoon", "Night"],
                    default=["Morning"],
                )
                meal_timing = st.selectbox(
                    "Meal Timing",
                    ["Before Food", "After Food", "With Food", "Anytime"],
                    index=1,
                )
                d1, d2 = st.columns(2)
                start_date = d1.date_input("Start Date", value=today)
                end_date = d2.date_input("End Date (optional)", value=None)

            notes = st.text_input("Notes (optional)", placeholder="Take with a full glass of water")
            if st.form_submit_button("Save Prescription", type="primary", use_container_width=True):
                if not name or not dosage or not time_of_day:
                    st.error("Please provide medicine name, dosage, and at least one time of day.")
                else:
                    add_medication(
                        user_id,
                        {
                            "name": name.strip(),
                            "dosage": dosage.strip(),
                            "frequency": frequency,
                            "time_of_day": time_of_day,
                            "meal_timing": meal_timing,
                            "start_date": start_date.isoformat(),
                            "end_date": end_date.isoformat() if end_date else None,
                            "notes": notes.strip(),
                        },
                    )
                    st.success(f"Added {name} to your schedule.")
                    st.rerun()

    meds = get_medications(user_id, active_only=True)
    logs = get_medication_logs(user_id, today)
    taken_keys = {(l["medication_id"], l["time_slot"]) for l in logs if l["status"] == "Taken"}

    st.subheader(f"Daily Timeline — {today.strftime('%b %d, %Y')}")
    cols = st.columns(3)
    slots = [("🌅 Morning", "Morning"), ("☀️ Afternoon", "Afternoon"), ("🌙 Night", "Night")]

    for col, (title, slot_key) in zip(cols, slots):
        with col:
            st.markdown(f"#### {title}")
            slot_meds = [m for m in meds if slot_key in (m.get("time_of_day") or [])]
            if not slot_meds:
                st.caption("No doses scheduled.")
            for m in slot_meds:
                is_taken = (m["id"], slot_key) in taken_keys
                checked = st.checkbox(
                    f"**{m['name']}** ({m['dosage']})\n\n_{m.get('meal_timing', 'After Food')}_",
                    value=is_taken,
                    key=f"tl_{m['id']}_{slot_key}",
                )
                if checked != is_taken:
                    log_medication_dose(
                        user_id,
                        m["id"],
                        today,
                        slot_key,
                        status="Taken" if checked else "Skipped",
                    )
                    st.rerun()

    if meds:
        st.divider()
        st.subheader("Active Prescriptions")
        for m in meds:
            c1, c2 = st.columns([5, 1])
            c1.markdown(
                f"**{m['name']}** · {m['dosage']} · {m['frequency']} · "
                f"{', '.join(m.get('time_of_day') or [])} ({m.get('meal_timing')})"
            )
            if c2.button("Remove", key=f"del_med_{m['id']}"):
                delete_medication(m["id"])
                st.rerun()
