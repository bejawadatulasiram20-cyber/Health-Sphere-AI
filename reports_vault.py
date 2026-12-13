"""Module 6: Medical Reports Vault (Supabase Storage + AI Summary)."""

import io
from datetime import date
from typing import Any, Dict

import streamlit as st
from pypdf import PdfReader

from services.ai_service import summarize_medical_report
from services.supabase_client import (
    delete_medical_report,
    get_medical_reports,
    get_report_signed_url,
    update_report_summary,
    upload_medical_report,
)


def _extract_pdf_text(file_bytes: bytes) -> str:
    try:
        reader = PdfReader(io.BytesIO(file_bytes))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    except Exception:
        return ""


def render_reports_vault(user: Dict[str, Any]) -> None:
    st.title("📁 Medical Reports Vault")
    st.caption("Securely store, categorize, and summarize your Lab Tests, Prescriptions, and Scans.")

    user_id = user["id"]

    with st.expander("⬆️ Upload New Medical Report", expanded=False):
        with st.form("upload_report_form"):
            title = st.text_input("Report Title", placeholder="e.g., Complete Blood Count (CBC)")
            c1, c2 = st.columns(2)
            category = c1.selectbox("Category", ["Lab Tests", "Prescriptions", "Scans", "Other"])
            report_date = c2.date_input("Report Date", value=date.today())
            uploaded = st.file_uploader(
                "Choose PDF or Image", type=["pdf", "png", "jpg", "jpeg"]
            )
            if st.form_submit_button("Upload to Vault", type="primary", use_container_width=True):
                if not title or not uploaded:
                    st.error("Please provide a title and select a file.")
                else:
                    file_bytes = uploaded.read()
                    res = upload_medical_report(
                        user_id=user_id,
                        file_bytes=file_bytes,
                        filename=uploaded.name,
                        content_type=uploaded.type or "application/octet-stream",
                        title=title.strip(),
                        category=category,
                        report_date=report_date,
                    )
                    if "error" in res:
                        st.error(res["error"])
                    else:
                        if uploaded.type == "application/pdf":
                            text = _extract_pdf_text(file_bytes)
                            if text.strip() and res.get("id"):
                                st.session_state[f"report_text_{res['id']}"] = text
                        st.success("Report uploaded securely!")
                        st.rerun()

    reports = get_medical_reports(user_id)
    filter_cat = st.selectbox("Filter by Category", ["All", "Lab Tests", "Prescriptions", "Scans", "Other"])
    if filter_cat != "All":
        reports = [r for r in reports if r.get("category") == filter_cat]

    if not reports:
        st.info("No medical reports found in this category.")
        return

    for r in reports:
        with st.container(border=True):
            c1, c2, c3 = st.columns([3, 1.2, 1])
            c1.markdown(f"**{r['title']}**  \n`{r['category']}` · 📅 {r.get('report_date', '')}")

            signed_url = get_report_signed_url(r["file_path"])
            if signed_url:
                c2.link_button("⬇️ View / Download", signed_url, use_container_width=True)

            if c3.button("🗑️ Delete", key=f"del_rep_{r['id']}", use_container_width=True):
                delete_medical_report(r["id"], r["file_path"])
                st.rerun()

            if r.get("ai_summary"):
                with st.expander("✨ AI Plain-Language Summary"):
                    st.markdown(r["ai_summary"])
            else:
                if st.button("✨ Generate AI Summary", key=f"sum_{r['id']}"):
                    cached_text = st.session_state.get(f"report_text_{r['id']}", "")
                    if not cached_text:
                        cached_text = f"Report Title: {r['title']}, Category: {r['category']}, Date: {r.get('report_date')}."
                    with st.spinner("Analyzing report..."):
                        summary = summarize_medical_report(cached_text, r["title"])
                        update_report_summary(r["id"], summary)
                    st.rerun()
