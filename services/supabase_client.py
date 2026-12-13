"""Supabase client, authentication, database CRUD, and storage helpers."""

import os
from datetime import date, datetime
from typing import Any, Dict, List, Optional

import streamlit as st
from dotenv import load_dotenv
from supabase import Client, create_client

from services.sqlite_client import (
    sqlite_add_appointment,
    sqlite_add_medication,
    sqlite_add_vitals_log,
    sqlite_delete_medical_report,
    sqlite_delete_medication,
    sqlite_get_appointments,
    sqlite_get_chat_history,
    sqlite_get_medical_reports,
    sqlite_get_medication_logs,
    sqlite_get_medications,
    sqlite_get_profile,
    sqlite_get_vitals_logs,
    sqlite_log_medication_dose,
    sqlite_reset_password,
    sqlite_save_chat_message,
    sqlite_sign_in,
    sqlite_sign_up,
    sqlite_update_appointment,
    sqlite_update_report_summary,
    sqlite_upload_medical_report,
    sqlite_upsert_profile,
)

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")
USE_SQLITE = os.getenv("USE_SQLITE", "false").lower() == "true"
REPORTS_BUCKET = "medical-reports"


def is_supabase_configured() -> bool:
    """Return True when valid-looking Supabase credentials are present and SQLite is not forced."""
    if USE_SQLITE:
        return False
    return bool(
        SUPABASE_URL
        and SUPABASE_KEY
        and "your-project-id" not in SUPABASE_URL
        and "your-supabase-anon-key" not in SUPABASE_KEY
    )


@st.cache_resource
def _base_client() -> Optional[Client]:
    """Create a cached base Supabase client."""
    if not is_supabase_configured():
        return None
    return create_client(SUPABASE_URL, SUPABASE_KEY)


def get_supabase() -> Optional[Client]:
    """Return a Supabase client authenticated with the current user's session."""
    client = _base_client()
    if client is None:
        return None
    access_token = st.session_state.get("access_token")
    refresh_token = st.session_state.get("refresh_token")
    if access_token and refresh_token:
        try:
            client.auth.set_session(access_token, refresh_token)
        except Exception:
            pass
    return client


# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------

def sign_in(email: str, password: str) -> Dict[str, Any]:
    if not is_supabase_configured():
        return sqlite_sign_in(email, password)
    client = _base_client()
    if client is None:
        return {"error": "Supabase is not configured. Check your .env file."}
    try:
        res = client.auth.sign_in_with_password({"email": email, "password": password})
        if res.session:
            st.session_state["access_token"] = res.session.access_token
            st.session_state["refresh_token"] = res.session.refresh_token
            st.session_state["user"] = {
                "id": res.user.id,
                "email": res.user.email,
            }
        return {"user": res.user, "session": res.session}
    except Exception as exc:
        return {"error": str(exc)}


def sign_up(email: str, password: str, full_name: str) -> Dict[str, Any]:
    if not is_supabase_configured():
        return sqlite_sign_up(email, password, full_name)
    client = _base_client()
    if client is None:
        return {"error": "Supabase is not configured. Check your .env file."}
    try:
        res = client.auth.sign_up(
            {
                "email": email,
                "password": password,
                "options": {"data": {"full_name": full_name}},
            }
        )
        if res.session:
            st.session_state["access_token"] = res.session.access_token
            st.session_state["refresh_token"] = res.session.refresh_token
            st.session_state["user"] = {
                "id": res.user.id,
                "email": res.user.email,
            }
        return {"user": res.user, "session": res.session}
    except Exception as exc:
        return {"error": str(exc)}


def reset_password(email: str) -> Dict[str, Any]:
    if not is_supabase_configured():
        return sqlite_reset_password(email)
    client = _base_client()
    if client is None:
        return {"error": "Supabase is not configured."}
    try:
        client.auth.reset_password_for_email(email)
        return {"ok": True}
    except Exception as exc:
        return {"error": str(exc)}


def sign_out() -> None:
    client = get_supabase()
    if client is not None:
        try:
            client.auth.sign_out()
        except Exception:
            pass
    for key in ["access_token", "refresh_token", "user", "profile", "chat_messages"]:
        st.session_state.pop(key, None)


# ---------------------------------------------------------------------------
# Profiles
# ---------------------------------------------------------------------------

def get_profile(user_id: str) -> Optional[Dict[str, Any]]:
    if not is_supabase_configured():
        return sqlite_get_profile(user_id)
    client = get_supabase()
    if client is None:
        return None
    res = client.table("profiles").select("*").eq("id", user_id).maybe_single().execute()
    return res.data


def upsert_profile(user_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
    if not is_supabase_configured():
        return sqlite_upsert_profile(user_id, data)
    client = get_supabase()
    if client is None:
        return {}
    payload = {"id": user_id, **data, "updated_at": datetime.utcnow().isoformat()}
    res = client.table("profiles").upsert(payload).execute()
    return res.data[0] if res.data else {}


# ---------------------------------------------------------------------------
# Medications & Adherence Logs
# ---------------------------------------------------------------------------

def get_medications(user_id: str, active_only: bool = True) -> List[Dict[str, Any]]:
    if not is_supabase_configured():
        return sqlite_get_medications(user_id, active_only)
    client = get_supabase()
    if client is None:
        return []
    query = client.table("medications").select("*").eq("user_id", user_id)
    if active_only:
        query = query.eq("is_active", True)
    res = query.order("created_at", desc=True).execute()
    return res.data or []


def add_medication(user_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
    if not is_supabase_configured():
        return sqlite_add_medication(user_id, data)
    client = get_supabase()
    if client is None:
        return {}
    payload = {"user_id": user_id, **data}
    res = client.table("medications").insert(payload).execute()
    return res.data[0] if res.data else {}


def delete_medication(med_id: str) -> None:
    if not is_supabase_configured():
        sqlite_delete_medication(med_id)
        return
    client = get_supabase()
    if client is not None:
        client.table("medications").delete().eq("id", med_id).execute()


def get_medication_logs(user_id: str, target_date: date) -> List[Dict[str, Any]]:
    if not is_supabase_configured():
        return sqlite_get_medication_logs(user_id, target_date)
    client = get_supabase()
    if client is None:
        return []
    res = (
        client.table("medication_logs")
        .select("*")
        .eq("user_id", user_id)
        .eq("scheduled_date", target_date.isoformat())
        .execute()
    )
    return res.data or []


def log_medication_dose(
    user_id: str,
    medication_id: str,
    scheduled_date: date,
    time_slot: str,
    status: str = "Taken",
) -> None:
    if not is_supabase_configured():
        sqlite_log_medication_dose(user_id, medication_id, scheduled_date, time_slot, status)
        return
    client = get_supabase()
    if client is None:
        return
    payload = {
        "user_id": user_id,
        "medication_id": medication_id,
        "scheduled_date": scheduled_date.isoformat(),
        "time_slot": time_slot,
        "status": status,
        "taken_at": datetime.utcnow().isoformat(),
    }
    client.table("medication_logs").upsert(
        payload, on_conflict="medication_id,scheduled_date,time_slot"
    ).execute()


# ---------------------------------------------------------------------------
# Vitals Logs
# ---------------------------------------------------------------------------

def get_vitals_logs(user_id: str, limit: int = 60) -> List[Dict[str, Any]]:
    if not is_supabase_configured():
        return sqlite_get_vitals_logs(user_id, limit)
    client = get_supabase()
    if client is None:
        return []
    res = (
        client.table("vitals_logs")
        .select("*")
        .eq("user_id", user_id)
        .order("recorded_at", desc=False)
        .limit(limit)
        .execute()
    )
    return res.data or []


def add_vitals_log(user_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
    if not is_supabase_configured():
        return sqlite_add_vitals_log(user_id, data)
    client = get_supabase()
    if client is None:
        return {}
    payload = {"user_id": user_id, **data}
    res = client.table("vitals_logs").insert(payload).execute()
    return res.data[0] if res.data else {}


# ---------------------------------------------------------------------------
# Appointments
# ---------------------------------------------------------------------------

def get_appointments(user_id: str) -> List[Dict[str, Any]]:
    if not is_supabase_configured():
        return sqlite_get_appointments(user_id)
    client = get_supabase()
    if client is None:
        return []
    res = (
        client.table("appointments")
        .select("*")
        .eq("user_id", user_id)
        .order("appointment_date", desc=False)
        .execute()
    )
    return res.data or []


def add_appointment(user_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
    if not is_supabase_configured():
        return sqlite_add_appointment(user_id, data)
    client = get_supabase()
    if client is None:
        return {}
    payload = {"user_id": user_id, **data}
    res = client.table("appointments").insert(payload).execute()
    return res.data[0] if res.data else {}


def update_appointment(appt_id: str, data: Dict[str, Any]) -> None:
    if not is_supabase_configured():
        sqlite_update_appointment(appt_id, data)
        return
    client = get_supabase()
    if client is not None:
        client.table("appointments").update(data).eq("id", appt_id).execute()


# ---------------------------------------------------------------------------
# Medical Reports & Storage
# ---------------------------------------------------------------------------

def get_medical_reports(user_id: str) -> List[Dict[str, Any]]:
    if not is_supabase_configured():
        return sqlite_get_medical_reports(user_id)
    client = get_supabase()
    if client is None:
        return []
    res = (
        client.table("medical_reports")
        .select("*")
        .eq("user_id", user_id)
        .order("report_date", desc=True)
        .execute()
    )
    return res.data or []


def upload_medical_report(
    user_id: str,
    file_bytes: bytes,
    filename: str,
    content_type: str,
    title: str,
    category: str,
    report_date: date,
) -> Dict[str, Any]:
    if not is_supabase_configured():
        return sqlite_upload_medical_report(
            user_id, file_bytes, filename, content_type, title, category, report_date
        )
    client = get_supabase()
    if client is None:
        return {"error": "Supabase is not configured."}
    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    safe_name = filename.replace(" ", "_")
    storage_path = f"{user_id}/{timestamp}_{safe_name}"

    client.storage.from_(REPORTS_BUCKET).upload(
        path=storage_path,
        file=file_bytes,
        file_options={"content-type": content_type},
    )

    record = {
        "user_id": user_id,
        "title": title,
        "category": category,
        "file_path": storage_path,
        "file_type": content_type,
        "report_date": report_date.isoformat(),
    }
    res = client.table("medical_reports").insert(record).execute()
    return res.data[0] if res.data else {}


def get_report_signed_url(file_path: str, expires_in: int = 300) -> str:
    client = get_supabase()
    if client is None:
        return ""
    res = client.storage.from_(REPORTS_BUCKET).create_signed_url(file_path, expires_in)
    return res.get("signedURL", "") if isinstance(res, dict) else ""


def update_report_summary(report_id: str, summary: str) -> None:
    if not is_supabase_configured():
        sqlite_update_report_summary(report_id, summary)
        return
    client = get_supabase()
    if client is not None:
        client.table("medical_reports").update({"ai_summary": summary}).eq("id", report_id).execute()


def delete_medical_report(report_id: str, file_path: str) -> None:
    if not is_supabase_configured():
        sqlite_delete_medical_report(report_id, file_path)
        return
    client = get_supabase()
    if client is None:
        return
    try:
        client.storage.from_(REPORTS_BUCKET).remove([file_path])
    except Exception:
        pass
    client.table("medical_reports").delete().eq("id", report_id).execute()


# ---------------------------------------------------------------------------
# AI Chat History
# ---------------------------------------------------------------------------

def get_chat_history(user_id: str, limit: int = 40) -> List[Dict[str, Any]]:
    if not is_supabase_configured():
        return sqlite_get_chat_history(user_id, limit)
    client = get_supabase()
    if client is None:
        return []
    res = (
        client.table("ai_chat_history")
        .select("*")
        .eq("user_id", user_id)
        .order("created_at", desc=False)
        .limit(limit)
        .execute()
    )
    return res.data or []


def save_chat_message(
    user_id: str,
    role: str,
    content: str,
    recommended_specialty: Optional[str] = None,
) -> None:
    if not is_supabase_configured():
        sqlite_save_chat_message(user_id, role, content, recommended_specialty)
        return
    client = get_supabase()
    if client is None:
        return
    client.table("ai_chat_history").insert(
        {
            "user_id": user_id,
            "role": role,
            "content": content,
            "recommended_specialty": recommended_specialty,
        }
    ).execute()
