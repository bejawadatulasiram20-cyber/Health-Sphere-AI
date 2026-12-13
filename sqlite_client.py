"""Local SQLite backend for zero-config offline/local execution."""

import hashlib
import json
import os
import sqlite3
import uuid
from datetime import date, datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import streamlit as st

DB_PATH = Path("healthsphere.db")
LOCAL_REPORTS_DIR = Path("local_reports")


def _get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_sqlite_db() -> None:
    """Create SQLite tables if they do not exist."""
    LOCAL_REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    with _get_conn() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                full_name TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS profiles (
                id TEXT PRIMARY KEY,
                full_name TEXT,
                age INTEGER,
                gender TEXT,
                blood_group TEXT,
                height_cm REAL,
                weight_kg REAL,
                bmi REAL,
                allergies TEXT DEFAULT '[]',
                chronic_conditions TEXT DEFAULT '[]',
                emergency_contact_name TEXT,
                emergency_contact_phone TEXT,
                emergency_contact_relation TEXT,
                onboarding_completed INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS medications (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                name TEXT NOT NULL,
                dosage TEXT NOT NULL,
                frequency TEXT NOT NULL,
                time_of_day TEXT NOT NULL DEFAULT '["Morning"]',
                meal_timing TEXT NOT NULL DEFAULT 'After Food',
                start_date TEXT NOT NULL,
                end_date TEXT,
                notes TEXT,
                is_active INTEGER DEFAULT 1,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS medication_logs (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                medication_id TEXT NOT NULL,
                scheduled_date TEXT NOT NULL,
                time_slot TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Taken',
                taken_at TEXT DEFAULT CURRENT_TIMESTAMP,
                UNIQUE (medication_id, scheduled_date, time_slot)
            );

            CREATE TABLE IF NOT EXISTS vitals_logs (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                recorded_at TEXT NOT NULL,
                systolic_bp INTEGER,
                diastolic_bp INTEGER,
                blood_sugar REAL,
                heart_rate INTEGER,
                weight_kg REAL,
                sleep_hours REAL,
                notes TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS appointments (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                doctor_name TEXT NOT NULL,
                specialty TEXT NOT NULL,
                clinic_location TEXT,
                appointment_date TEXT NOT NULL,
                appointment_time TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Scheduled',
                pre_visit_notes TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS medical_reports (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                title TEXT NOT NULL,
                category TEXT NOT NULL,
                file_path TEXT NOT NULL,
                file_type TEXT,
                report_date TEXT,
                ai_summary TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS ai_chat_history (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                recommended_specialty TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            """
        )


def _hash_pw(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------

def sqlite_sign_in(email: str, password: str) -> Dict[str, Any]:
    init_sqlite_db()
    with _get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE email = ? AND password_hash = ?",
            (email.strip().lower(), _hash_pw(password)),
        ).fetchone()
    if not row:
        return {"error": "Invalid email or password."}
    st.session_state["user"] = {"id": row["id"], "email": row["email"]}
    return {"user": st.session_state["user"]}


def sqlite_sign_up(email: str, password: str, full_name: str) -> Dict[str, Any]:
    init_sqlite_db()
    user_id = str(uuid.uuid4())
    clean_email = email.strip().lower()
    try:
        with _get_conn() as conn:
            conn.execute(
                "INSERT INTO users (id, email, password_hash, full_name) VALUES (?, ?, ?, ?)",
                (user_id, clean_email, _hash_pw(password), full_name.strip()),
            )
            conn.execute(
                "INSERT INTO profiles (id, full_name) VALUES (?, ?)",
                (user_id, full_name.strip()),
            )
    except sqlite3.IntegrityError:
        return {"error": "An account with this email already exists."}
    st.session_state["user"] = {"id": user_id, "email": clean_email}
    return {"user": st.session_state["user"]}


def sqlite_reset_password(email: str) -> Dict[str, Any]:
    return {"ok": True}


# ---------------------------------------------------------------------------
# Profiles
# ---------------------------------------------------------------------------

def sqlite_get_profile(user_id: str) -> Optional[Dict[str, Any]]:
    init_sqlite_db()
    with _get_conn() as conn:
        row = conn.execute("SELECT * FROM profiles WHERE id = ?", (user_id,)).fetchone()
    if not row:
        return None
    data = dict(row)
    data["allergies"] = json.loads(data.get("allergies") or "[]")
    data["chronic_conditions"] = json.loads(data.get("chronic_conditions") or "[]")
    data["onboarding_completed"] = bool(data.get("onboarding_completed"))
    return data


def sqlite_upsert_profile(user_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
    init_sqlite_db()
    with _get_conn() as conn:
        conn.execute(
            """
            INSERT INTO profiles (
                id, full_name, age, gender, blood_group, height_cm, weight_kg, bmi,
                allergies, chronic_conditions, emergency_contact_name,
                emergency_contact_phone, emergency_contact_relation,
                onboarding_completed, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                full_name=excluded.full_name,
                age=excluded.age,
                gender=excluded.gender,
                blood_group=excluded.blood_group,
                height_cm=excluded.height_cm,
                weight_kg=excluded.weight_kg,
                bmi=excluded.bmi,
                allergies=excluded.allergies,
                chronic_conditions=excluded.chronic_conditions,
                emergency_contact_name=excluded.emergency_contact_name,
                emergency_contact_phone=excluded.emergency_contact_phone,
                emergency_contact_relation=excluded.emergency_contact_relation,
                onboarding_completed=excluded.onboarding_completed,
                updated_at=excluded.updated_at
            """,
            (
                user_id,
                data.get("full_name"),
                data.get("age"),
                data.get("gender"),
                data.get("blood_group"),
                data.get("height_cm"),
                data.get("weight_kg"),
                data.get("bmi"),
                json.dumps(data.get("allergies") or []),
                json.dumps(data.get("chronic_conditions") or []),
                data.get("emergency_contact_name"),
                data.get("emergency_contact_phone"),
                data.get("emergency_contact_relation"),
                1 if data.get("onboarding_completed") else 0,
                datetime.utcnow().isoformat(),
            ),
        )
    return sqlite_get_profile(user_id) or {}


# ---------------------------------------------------------------------------
# Medications
# ---------------------------------------------------------------------------

def sqlite_get_medications(user_id: str, active_only: bool = True) -> List[Dict[str, Any]]:
    init_sqlite_db()
    query = "SELECT * FROM medications WHERE user_id = ?"
    if active_only:
        query += " AND is_active = 1"
    query += " ORDER BY created_at DESC"
    with _get_conn() as conn:
        rows = conn.execute(query, (user_id,)).fetchall()
    result = []
    for r in rows:
        d = dict(r)
        d["time_of_day"] = json.loads(d.get("time_of_day") or '["Morning"]')
        d["is_active"] = bool(d.get("is_active"))
        result.append(d)
    return result


def sqlite_add_medication(user_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
    init_sqlite_db()
    med_id = str(uuid.uuid4())
    with _get_conn() as conn:
        conn.execute(
            """
            INSERT INTO medications (id, user_id, name, dosage, frequency, time_of_day, meal_timing, start_date, end_date, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                med_id,
                user_id,
                data["name"],
                data["dosage"],
                data["frequency"],
                json.dumps(data.get("time_of_day") or ["Morning"]),
                data.get("meal_timing", "After Food"),
                data.get("start_date", date.today().isoformat()),
                data.get("end_date"),
                data.get("notes", ""),
            ),
        )
    return {"id": med_id, **data}


def sqlite_delete_medication(med_id: str) -> None:
    with _get_conn() as conn:
        conn.execute("DELETE FROM medications WHERE id = ?", (med_id,))


def sqlite_get_medication_logs(user_id: str, target_date: date) -> List[Dict[str, Any]]:
    init_sqlite_db()
    with _get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM medication_logs WHERE user_id = ? AND scheduled_date = ?",
            (user_id, target_date.isoformat()),
        ).fetchall()
    return [dict(r) for r in rows]


def sqlite_log_medication_dose(
    user_id: str, medication_id: str, scheduled_date: date, time_slot: str, status: str = "Taken"
) -> None:
    init_sqlite_db()
    with _get_conn() as conn:
        conn.execute(
            """
            INSERT INTO medication_logs (id, user_id, medication_id, scheduled_date, time_slot, status, taken_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(medication_id, scheduled_date, time_slot) DO UPDATE SET
                status=excluded.status,
                taken_at=excluded.taken_at
            """,
            (
                str(uuid.uuid4()),
                user_id,
                medication_id,
                scheduled_date.isoformat(),
                time_slot,
                status,
                datetime.utcnow().isoformat(),
            ),
        )


# ---------------------------------------------------------------------------
# Vitals
# ---------------------------------------------------------------------------

def sqlite_get_vitals_logs(user_id: str, limit: int = 60) -> List[Dict[str, Any]]:
    init_sqlite_db()
    with _get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM vitals_logs WHERE user_id = ? ORDER BY recorded_at ASC LIMIT ?",
            (user_id, limit),
        ).fetchall()
    return [dict(r) for r in rows]


def sqlite_add_vitals_log(user_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
    init_sqlite_db()
    vid = str(uuid.uuid4())
    with _get_conn() as conn:
        conn.execute(
            """
            INSERT INTO vitals_logs (id, user_id, recorded_at, systolic_bp, diastolic_bp, blood_sugar, heart_rate, weight_kg, sleep_hours, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                vid,
                user_id,
                data.get("recorded_at", datetime.utcnow().isoformat()),
                data.get("systolic_bp"),
                data.get("diastolic_bp"),
                data.get("blood_sugar"),
                data.get("heart_rate"),
                data.get("weight_kg"),
                data.get("sleep_hours"),
                data.get("notes", ""),
            ),
        )
    return {"id": vid, **data}


# ---------------------------------------------------------------------------
# Appointments
# ---------------------------------------------------------------------------

def sqlite_get_appointments(user_id: str) -> List[Dict[str, Any]]:
    init_sqlite_db()
    with _get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM appointments WHERE user_id = ? ORDER BY appointment_date ASC",
            (user_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def sqlite_add_appointment(user_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
    init_sqlite_db()
    aid = str(uuid.uuid4())
    with _get_conn() as conn:
        conn.execute(
            """
            INSERT INTO appointments (id, user_id, doctor_name, specialty, clinic_location, appointment_date, appointment_time, status, pre_visit_notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                aid,
                user_id,
                data["doctor_name"],
                data["specialty"],
                data.get("clinic_location", ""),
                data["appointment_date"],
                data["appointment_time"],
                data.get("status", "Scheduled"),
                data.get("pre_visit_notes", ""),
            ),
        )
    return {"id": aid, **data}


def sqlite_update_appointment(appt_id: str, data: Dict[str, Any]) -> None:
    if "status" in data:
        with _get_conn() as conn:
            conn.execute("UPDATE appointments SET status = ? WHERE id = ?", (data["status"], appt_id))


# ---------------------------------------------------------------------------
# Medical Reports
# ---------------------------------------------------------------------------

def sqlite_get_medical_reports(user_id: str) -> List[Dict[str, Any]]:
    init_sqlite_db()
    with _get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM medical_reports WHERE user_id = ? ORDER BY report_date DESC",
            (user_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def sqlite_upload_medical_report(
    user_id: str,
    file_bytes: bytes,
    filename: str,
    content_type: str,
    title: str,
    category: str,
    report_date: date,
) -> Dict[str, Any]:
    init_sqlite_db()
    user_dir = LOCAL_REPORTS_DIR / user_id
    user_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    dest = user_dir / f"{ts}_{filename.replace(' ', '_')}"
    dest.write_bytes(file_bytes)

    rid = str(uuid.uuid4())
    with _get_conn() as conn:
        conn.execute(
            """
            INSERT INTO medical_reports (id, user_id, title, category, file_path, file_type, report_date)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (rid, user_id, title, category, str(dest), content_type, report_date.isoformat()),
        )
    return {"id": rid, "title": title, "category": category, "file_path": str(dest)}


def sqlite_update_report_summary(report_id: str, summary: str) -> None:
    with _get_conn() as conn:
        conn.execute("UPDATE medical_reports SET ai_summary = ? WHERE id = ?", (summary, report_id))


def sqlite_delete_medical_report(report_id: str, file_path: str) -> None:
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
    except Exception:
        pass
    with _get_conn() as conn:
        conn.execute("DELETE FROM medical_reports WHERE id = ?", (report_id,))


# ---------------------------------------------------------------------------
# AI Chat History
# ---------------------------------------------------------------------------

def sqlite_get_chat_history(user_id: str, limit: int = 40) -> List[Dict[str, Any]]:
    init_sqlite_db()
    with _get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM ai_chat_history WHERE user_id = ? ORDER BY created_at ASC LIMIT ?",
            (user_id, limit),
        ).fetchall()
    return [dict(r) for r in rows]


def sqlite_save_chat_message(
    user_id: str, role: str, content: str, recommended_specialty: Optional[str] = None
) -> None:
    init_sqlite_db()
    with _get_conn() as conn:
        conn.execute(
            """
            INSERT INTO ai_chat_history (id, user_id, role, content, recommended_specialty)
            VALUES (?, ?, ?, ?, ?)
            """,
            (str(uuid.uuid4()), user_id, role, content, recommended_specialty),
        )
