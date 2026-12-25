"""Adds invented patients, cases and bookings for the demo."""
from datetime import datetime, timedelta

import booking
import database


def seed(db, now):
    """Fill an empty database. Return False if it already has patients."""
    if database.list_patients(db):
        return False
    today = now.date()

    # Patients who can book in the demo: name, case, earliest return date
    for name, case, earliest in [
        ("Patient A", None, None),
        ("Patient B", "cavity", None),
        ("Patient C", "tooth extraction", (today + timedelta(days=7)).isoformat()),
        ("Patient D", "dental implant", None),
    ]:
        patient_id = database.add_patient(db, name)
        if case:
            _expect("M8", booking.set_case(db, patient_id, case, earliest, now))

    # Patients who already have a booking, on the next two working days (today counts).
    # They booked yesterday at 08:00, so every rule in booking.py is still checked.
    yesterday = datetime.combine(today, datetime.min.time()) + timedelta(hours=8 - 24)
    days = [today + timedelta(days=n) for n in range(3)]
    day1, day2 = [d.isoformat() for d in days if d.weekday() != booking.FRIDAY][:2]  # R9
    for name, case, day, clock in [
        ("Patient E", None, day1, "09:00"),
        ("Patient F", "cavity", day1, "10:00"),
        ("Patient G", "dental implant", day1, "14:00"),
        ("Patient H", "temporary filling", day2, "09:30"),
    ]:
        patient_id = database.add_patient(db, name)
        if case:
            _expect("M8", booking.set_case(db, patient_id, case, None, yesterday))
        _expect("M1", booking.book_visit(db, patient_id, day, clock, yesterday))
    return True


def _expect(message_id, message):
    if message["id"] != message_id:
        raise RuntimeError(f"Demo data breaks a rule: {message['en']}")


if __name__ == "__main__":
    db = database.connect()
    added = seed(db, datetime.now())
    db.close()
    print("Demo data added." if added else "The database already has patients. Nothing changed.")
