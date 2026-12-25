"""The only file that talks to SQLite (ADR-003)."""
import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "dentapath.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS patients (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS cases (
    id INTEGER PRIMARY KEY,
    patient_id INTEGER NOT NULL REFERENCES patients(id),
    visit_type TEXT NOT NULL,
    earliest_return_date TEXT              -- like 2026-12-28, or empty
);
CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY,
    patient_id INTEGER NOT NULL REFERENCES patients(id),
    case_id INTEGER REFERENCES cases(id),  -- empty for a consultation
    visit_type TEXT NOT NULL,
    starts_at TEXT NOT NULL,               -- like 2026-12-28 09:00
    ends_at TEXT NOT NULL
);
"""


def connect(path=DB_PATH):
    """Open the database, and create the tables if they do not exist."""
    db = sqlite3.connect(path, isolation_level=None)  # we start transactions ourselves
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(SCHEMA)
    return db


@contextmanager
def transaction(db):
    """Lock the database for writing, then save everything or nothing (R13)."""
    db.execute("BEGIN IMMEDIATE")
    try:
        yield
    except BaseException:
        db.execute("ROLLBACK")
        raise
    db.execute("COMMIT")


# Patients

def add_patient(db, name):
    return db.execute("INSERT INTO patients (name) VALUES (?)", (name,)).lastrowid


def list_patients(db):
    return db.execute("SELECT id, name FROM patients ORDER BY id").fetchall()


def get_patient(db, patient_id):
    return db.execute("SELECT id, name FROM patients WHERE id = ?", (patient_id,)).fetchone()


# Cases

def open_cases(db, patient_id):
    """Cases without a booking: the current case or the next case."""
    return db.execute(
        "SELECT * FROM cases WHERE patient_id = ?"
        " AND id NOT IN (SELECT case_id FROM bookings WHERE case_id IS NOT NULL)",
        (patient_id,)).fetchall()


def add_case(db, patient_id, visit_type, earliest_return_date=None):
    return db.execute(
        "INSERT INTO cases (patient_id, visit_type, earliest_return_date) VALUES (?, ?, ?)",
        (patient_id, visit_type, earliest_return_date)).lastrowid


def update_case(db, case_id, visit_type, earliest_return_date=None):
    db.execute("UPDATE cases SET visit_type = ?, earliest_return_date = ? WHERE id = ?",
               (visit_type, earliest_return_date, case_id))


# Bookings

def add_booking(db, patient_id, case_id, visit_type, starts_at, ends_at):
    return db.execute(
        "INSERT INTO bookings (patient_id, case_id, visit_type, starts_at, ends_at)"
        " VALUES (?, ?, ?, ?, ?)",
        (patient_id, case_id, visit_type, starts_at, ends_at)).lastrowid


def upcoming_booking(db, patient_id, now):
    """The patient's booking that has not ended yet, or None."""
    return db.execute(
        "SELECT * FROM bookings WHERE patient_id = ? AND ends_at > ? ORDER BY starts_at",
        (patient_id, now)).fetchone()


def bookings_between(db, start, end):
    """All bookings that overlap the time from start to end."""
    return db.execute(
        "SELECT * FROM bookings WHERE starts_at < ? AND ends_at > ? ORDER BY starts_at",
        (end, start)).fetchall()
