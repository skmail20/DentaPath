"""All the rules from the specs in specs/. "now" is always passed in."""
import re
from datetime import date, datetime, time, timedelta

import database

# R7: visit type -> (Arabic name, minutes)
VISITS = {
    "consultation": ("استشارة", 30),
    "temporary filling": ("حشوة مؤقتة", 30),
    "cavity": ("علاج تسوس", 45),
    "tooth extraction": ("خلع سن", 45),
    "dental implant": ("زراعة سن", 60),
}
CASES = [visit for visit in VISITS if visit != "consultation"]  # R20

FRIDAY = 4                                      # R9
OPENS, CLOSES = time(9), time(17)               # R9, R11
BREAK_STARTS, BREAK_ENDS = time(13), time(14)   # R10
STEP = 15                                       # R12, minutes
NOTICE = timedelta(hours=2)                     # R14
DAYS_AHEAD = timedelta(days=30)                 # R16, R17

# R18: Arabic first, then English
MESSAGES = {
    "M1": ("تم تأكيد حجزك: {visit_ar} يوم {date} الساعة {time}.",
           "Your booking is confirmed: {visit} on {date} at {time}."),
    "M2": ("عذرًا، تم حجز هذا الوقت قبل قليل. الرجاء اختيار وقت آخر.",
           "Sorry, this time was just booked. Please choose another time."),
    "M3": ("لا توجد أوقات متاحة في هذا اليوم. الرجاء اختيار يوم آخر.",
           "There are no available times on this day. Please choose another day."),
    "M4": ("الرجاء تسجيل الدخول لحجز موعد.",
           "Please sign in to book a visit."),
    "M5": ("يمكنك الآن حجز استشارة فقط. سيحدد الطبيب حالتك بعدها.",
           "You can book only a consultation now. The doctor will set your case after it."),
    "M6": ("لديك حجز قادم يوم {date} الساعة {time}. لتغييره، الرجاء الاتصال بالعيادة.",
           "You already have an upcoming booking on {date} at {time}."
           " To change it, please call the clinic."),
    "M7": ("هذا الوقت غير متاح. الرجاء اختيار وقت من القائمة.",
           "This time is not available. Please choose a time from the list."),
    "M8": ("تم حفظ حالة المريض.",
           "The patient's case is saved."),
    "M9": ("الرجاء اختيار حالة وتاريخ صحيح.",
           "Please choose a case and a valid date."),
    "M10": ("لا توجد حجوزات في هذا اليوم.",
            "There are no bookings on this day."),
    "M11": ("العيادة مغلقة في هذا اليوم.",
            "The clinic is closed on this day."),
    "M12": ("الرجاء اختيار تاريخ صحيح.",
            "Please choose a valid date."),
}


# What the pages can ask for

def list_patients(db):
    return [dict(row) for row in database.list_patients(db)]


def list_cases():
    """The cases the doctor can choose (R20)."""
    return [{"visit_type": case, "visit_type_ar": VISITS[case][0]} for case in CASES]


def get_offer(db, patient_id, now):
    """Which visit the patient can book, and the first and last day."""
    problem = _cannot_book(db, patient_id, now)
    if problem:
        return {"visit_type": None, "visit_type_ar": None,
                "first_day": None, "last_day": None, "message": problem}
    visit_type, _, first_day, last_day = _next_visit(db, patient_id, now)
    return {
        "visit_type": visit_type,
        "visit_type_ar": VISITS[visit_type][0],
        "first_day": first_day.isoformat(),
        "last_day": last_day.isoformat(),
        "message": _message("M5") if visit_type == "consultation" else None,  # R2
    }


def get_times(db, patient_id, day_text, now):
    """The available times on one day."""
    problem = _cannot_book(db, patient_id, now)
    if problem:
        return {"times": [], "message": problem}
    visit_type, _, first_day, last_day = _next_visit(db, patient_id, now)
    day = _read_date(day_text)
    if day is None or not first_day <= day <= last_day:
        return {"times": [], "message": _message("M7")}
    times = []
    start = datetime.combine(day, OPENS)
    while start.time() < CLOSES:
        if _follows_rules(start, visit_type, first_day, last_day, now) \
                and _is_free(db, start, visit_type):
            times.append(start.strftime("%H:%M"))
        start += timedelta(minutes=STEP)  # R12
    return {"times": times, "message": None if times else _message("M3")}


def book_visit(db, patient_id, day_text, time_text, now):
    """Check every rule again, then save, in one transaction (R13)."""
    with database.transaction(db):
        problem = _cannot_book(db, patient_id, now)
        if problem:
            return problem
        visit_type, case_id, first_day, last_day = _next_visit(db, patient_id, now)
        day, clock = _read_date(day_text), _read_time(time_text)
        if day is None or clock is None:
            return _message("M7")
        start = datetime.combine(day, clock)
        if not _follows_rules(start, visit_type, first_day, last_day, now):
            return _message("M7")
        if not _is_free(db, start, visit_type):
            return _message("M2")
        database.add_booking(db, patient_id, case_id, visit_type,
                             _text(start), _text(_end(start, visit_type)))
        return _message("M1", visit=visit_type, visit_ar=VISITS[visit_type][0],
                        date=day_text, time=time_text)


def set_case(db, patient_id, visit_type, earliest_return_date, now):
    """The doctor sets a case (R20)."""
    earliest = None if earliest_return_date == "" else earliest_return_date  # optional
    if earliest is not None:
        day = _read_date(earliest)
        if day is None or day < now.date():  # today is allowed
            return _message("M9")
    if visit_type not in CASES:
        return _message("M9")
    with database.transaction(db):
        if database.get_patient(db, patient_id) is None:
            return _message("M9")
        open_cases = database.open_cases(db, patient_id)
        if open_cases:  # R4, R21: replace the current or next case
            database.update_case(db, open_cases[0]["id"], visit_type, earliest)
        else:
            database.add_case(db, patient_id, visit_type, earliest)
        return _message("M8")


def get_bookings(db, day_text, now):
    """The clinic's bookings on one day (R22 to R27). It only reads."""
    # No date (None) means the page was just opened: today (R22). An empty date is wrong (R27).
    day = now.date() if day_text is None else _read_date(day_text)
    if day is None:
        return {"date": None, "bookings": [], "message": _message("M12")}
    names = {patient["id"]: patient["name"] for patient in database.list_patients(db)}
    bookings = [{
        "start": row["starts_at"].split(" ")[1],
        "end": row["ends_at"].split(" ")[1],
        "patient": names[row["patient_id"]],
        "visit_type": row["visit_type"],
        "visit_type_ar": VISITS[row["visit_type"]][0],
    } for row in database.bookings_between(db, f"{day} 00:00", f"{day} 24:00")]
    message = None
    if day.weekday() == FRIDAY:  # R26: closed, even if there are bookings
        message = _message("M11")
    elif not bookings:  # R25
        message = _message("M10")
    return {"date": day.isoformat(), "bookings": bookings, "message": message}


# Rules

def _cannot_book(db, patient_id, now):
    """M4, M6, or None if the patient can book."""
    if database.get_patient(db, patient_id) is None:  # R1
        return _message("M4")
    booking = database.upcoming_booking(db, patient_id, _text(now))  # R6
    if booking:
        day, clock = booking["starts_at"].split(" ")
        return _message("M6", date=day, time=clock)
    return None


def _next_visit(db, patient_id, now):
    """Visit type, case id, first day and last day."""
    open_cases = database.open_cases(db, patient_id)  # R5: a booked case is not open
    visit_type, case_id, first_day = "consultation", None, now.date()  # R2, R17
    if open_cases:  # R3
        case = open_cases[0]
        visit_type, case_id = case["visit_type"], case["id"]
        if case["earliest_return_date"]:  # R15
            first_day = max(first_day, date.fromisoformat(case["earliest_return_date"]))
    last_day = first_day + min(DAYS_AHEAD, date.max - first_day)  # R16
    return visit_type, case_id, first_day, last_day


def _follows_rules(start, visit_type, first_day, last_day, now):
    if not first_day <= start.date() <= last_day:  # R15, R16, R17
        return False
    if start.weekday() == FRIDAY:  # R9
        return False
    if not OPENS <= start.time() < CLOSES:  # R9
        return False
    if start.minute % STEP != 0:  # R12
        return False
    if start < now + NOTICE:  # R14
        return False
    end = _end(start, visit_type)
    if end.time() > CLOSES:  # R11
        return False
    return end.time() <= BREAK_STARTS or start.time() >= BREAK_ENDS  # R10


def _is_free(db, start, visit_type):
    """R13: no other visit overlaps this one."""
    return not database.bookings_between(db, _text(start), _text(_end(start, visit_type)))


# Small helpers

def _end(start, visit_type):
    return start + timedelta(minutes=VISITS[visit_type][1])


def _text(moment):
    return moment.strftime("%Y-%m-%d %H:%M")  # R19


def _read_date(text):
    """A real date written like 2026-12-28, or None."""
    if not isinstance(text, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text):
        return None
    try:
        return date.fromisoformat(text)
    except ValueError:
        return None


def _read_time(text):
    """A real time written like 09:00, or None."""
    if not isinstance(text, str) or not re.fullmatch(r"[0-9]{2}:[0-9]{2}", text):
        return None
    try:
        return time.fromisoformat(text)
    except ValueError:
        return None


def _message(message_id, **values):
    arabic, english = MESSAGES[message_id]
    return {"id": message_id, "ar": arabic.format(**values), "en": english.format(**values)}
