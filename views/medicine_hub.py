"""Module 3: Medicine & Tablet Information Hub."""

import streamlit as st

from services.ai_service import lookup_medicine_ai
from services.medicine_db import search_medicines


def render_medicine_hub() -> None:
    st.title("💊 Medicine & Tablet Information Hub")
    st.caption("Search our clinical database for active ingredients, uses, dosage guidelines, side effects, and interactions.")

    query = st.text_input(
        "Search by medicine or active ingredient",
        placeholder="e.g., Paracetamol, Metformin, Atorvastatin, Amoxicillin...",
    )

    results = search_medicines(query)
    if results:
        for med in results:
            with st.expander(f"**{med['name']}** — {med['active_ingredient']}", expanded=bool(query)):
                st.markdown(f"**Primary Uses:** {med['primary_uses']}")
                st.markdown(f"**Standard Dosage Guidelines:** {med['dosage_guidelines']}")
                st.markdown(f"**Common Side Effects:** {med['side_effects']}")
                st.warning(f"**Drug Interaction & Safety Warnings:** {med['interactions']}")
    else:
        st.info(f"No exact match found for '{query}' in the local database.")
        if query and st.button(f"Ask AI to look up '{query}'", type="primary"):
            with st.spinner("Fetching clinical overview..."):
                info = lookup_medicine_ai(query)
            st.markdown(info)
