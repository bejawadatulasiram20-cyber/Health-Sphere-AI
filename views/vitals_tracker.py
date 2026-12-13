"""Module 5: Health Analysis & Vitals Tracker with Plotly Trend Charts."""

from datetime import datetime
from typing import Any, Dict

import pandas as pd
import plotly.express as px
import streamlit as st

from services.supabase_client import add_vitals_log, get_vitals_logs


def _bp_status(sys_bp: int, dia_bp: int) -> str:
    if sys_bp >= 140 or dia_bp >= 90:
        return '<span class="hs-badge-high">High Risk</span>'
    if sys_bp >= 120 or dia_bp >= 80:
        return '<span class="hs-badge-borderline">Borderline</span>'
    return '<span class="hs-badge-normal">Normal</span>'


def _sugar_status(sugar: float) -> str:
    if sugar >= 126:
        return '<span class="hs-badge-high">High Risk</span>'
    if sugar >= 100:
        return '<span class="hs-badge-borderline">Borderline</span>'
    return '<span class="hs-badge-normal">Normal</span>'


def render_vitals_tracker(user: Dict[str, Any]) -> None:
    st.title("📊 Health Analysis & Vitals Tracker")
    st.caption("Log your daily vitals and monitor trends against clinical reference ranges.")

    user_id = user["id"]

    with st.expander("➕ Log New Vitals", expanded=False):
        with st.form("vitals_form"):
            c1, c2, c3 = st.columns(3)
            with c1:
                sys_bp = st.number_input("Systolic BP (mmHg)", min_value=60, max_value=260, value=118)
                dia_bp = st.number_input("Diastolic BP (mmHg)", min_value=40, max_value=160, value=76)
            with c2:
                sugar = st.number_input("Blood Sugar (mg/dL)", min_value=30.0, max_value=500.0, value=95.0, step=1.0)
                hr = st.number_input("Heart Rate (bpm)", min_value=30, max_value=220, value=72)
            with c3:
                weight = st.number_input("Weight (kg)", min_value=20.0, max_value=300.0, value=70.0, step=0.5)
                sleep = st.number_input("Sleep (hours)", min_value=0.0, max_value=24.0, value=7.5, step=0.5)

            notes = st.text_input("Notes (optional)", placeholder="Fasting morning reading")
            if st.form_submit_button("Save Vitals", type="primary", use_container_width=True):
                add_vitals_log(
                    user_id,
                    {
                        "recorded_at": datetime.utcnow().isoformat(),
                        "systolic_bp": int(sys_bp),
                        "diastolic_bp": int(dia_bp),
                        "blood_sugar": float(sugar),
                        "heart_rate": int(hr),
                        "weight_kg": float(weight),
                        "sleep_hours": float(sleep),
                        "notes": notes.strip(),
                    },
                )
                st.success("Vitals logged successfully!")
                st.rerun()

    logs = get_vitals_logs(user_id, limit=60)
    if not logs:
        st.info("No vitals recorded yet. Use **Log New Vitals** above to start tracking.")
        return

    df = pd.DataFrame(logs)
    df["recorded_at"] = pd.to_datetime(df["recorded_at"])
    latest = df.iloc[-1]

    # Latest Status Indicators
    st.subheader("Latest Readings & Clinical Status")
    s1, s2, s3, s4 = st.columns(4)
    s1.markdown(
        f"**Blood Pressure:** {int(latest['systolic_bp'])}/{int(latest['diastolic_bp'])} mmHg "
        f"{_bp_status(int(latest['systolic_bp']), int(latest['diastolic_bp']))}",
        unsafe_allow_html=True,
    )
    s2.markdown(
        f"**Blood Sugar:** {latest['blood_sugar']} mg/dL {_sugar_status(float(latest['blood_sugar']))}",
        unsafe_allow_html=True,
    )
    s3.markdown(f"**Heart Rate:** {int(latest['heart_rate'])} bpm")
    s4.markdown(f"**Sleep:** {latest['sleep_hours']} hrs")

    st.divider()

    # Interactive Plotly Charts
    ch1, ch2 = st.columns(2)
    with ch1:
        fig_bp = px.line(
            df,
            x="recorded_at",
            y=["systolic_bp", "diastolic_bp"],
            title="Blood Pressure Trend (mmHg)",
            markers=True,
            color_discrete_sequence=["#0284C7", "#10B981"],
        )
        fig_bp.update_layout(plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF", legend_title_text="")
        st.plotly_chart(fig_bp, use_container_width=True)

    with ch2:
        fig_sugar = px.line(
            df,
            x="recorded_at",
            y="blood_sugar",
            title="Blood Sugar Trend (mg/dL)",
            markers=True,
            color_discrete_sequence=["#0284C7"],
        )
        fig_sugar.update_layout(plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF")
        st.plotly_chart(fig_sugar, use_container_width=True)

    ch3, ch4 = st.columns(2)
    with ch3:
        fig_hr = px.line(
            df,
            x="recorded_at",
            y="heart_rate",
            title="Heart Rate Trend (bpm)",
            markers=True,
            color_discrete_sequence=["#10B981"],
        )
        fig_hr.update_layout(plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF")
        st.plotly_chart(fig_hr, use_container_width=True)

    with ch4:
        fig_sleep = px.bar(
            df,
            x="recorded_at",
            y="sleep_hours",
            title="Sleep Duration (hours)",
            color_discrete_sequence=["#0284C7"],
        )
        fig_sleep.update_layout(plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF")
        st.plotly_chart(fig_sleep, use_container_width=True)
