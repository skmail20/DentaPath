# DentaPath: Architecture

**Status: Built.** We checked every name here against the code on 2026-12-25.

What we build: [PRODUCT.md](PRODUCT.md), [Spec 001](../specs/001-book-by-case.md) and [Spec 002](../specs/002-clinic-bookings.md). Why: [ADR-001](decisions/ADR-001-doctor-sets-case.md), [ADR-002](decisions/ADR-002-first-visit-consultation.md) and [ADR-003](decisions/ADR-003-sqlite-database.md).
IDs such as R10, M7 and AC5 are in the specs: up to R21, M9 and AC20 in Spec 001, the rest in Spec 002. IDs such as T01 are in [tests 001](../tests/tests-001.md) (up to T33) and [tests 002](../tests/tests-002.md).

DentaPath is a small website with Python and SQLite. It uses only Python's standard library (`http.server`, `sqlite3`, `unittest`), so there is nothing to install except Python.

## Parts

| File | What it does | Status |
|---|---|---|
| `src/server.py` | Runs the website, receives requests from the pages, and asks `booking.py` | Built |
| `src/booking.py` | All the rules from the specs, and the message texts (M1 to M12) | Built |
| `src/database.py` | The only file that talks to SQLite | Built |
| `src/seed.py` | Adds invented patients and some cases for the demo | Built |
| `src/static/index.html`, `src/static/app.js` | The patient's booking page | Built |
| `src/static/doctor.html`, `src/static/doctor.js` | The doctor page, to set a case | Built |
| `src/static/bookings.html`, `src/static/bookings.js` | The bookings page, to see the clinic's bookings for one day | Built |
| `tests/test_booking.py` | Runs the tests from `tests/tests-001.md` and `tests/tests-002.md` on a separate test database | Built |
| `dentapath.db` | The database file. Not saved in Git | Created when you first use `seed.py` or the website |
| `.gitignore` | Keeps `dentapath.db` out of Git | Built |
| `README.md` | How to run the website and the tests | Built |

## How the parts talk to each other

    page (HTML + JS)  <-->  server.py  <-->  booking.py  <-->  database.py  <-->  dentapath.db

- The pages show what the server sends. They have no rules.
- `server.py` passes the current time ("now") to `booking.py`. The tests pass a fixed time instead.
- `server.py` opens a new database connection for each request. It serves only the files in `src/static`.
- `booking.py` never uses SQLite directly. It asks `database.py`.

| Request | Used by | Function in `booking.py` |
|---|---|---|
| `GET /api/patients` | Patient page and doctor page | `list_patients` |
| `GET /api/cases` | Doctor page | `list_cases` |
| `GET /api/offer` | Patient page | `get_offer` |
| `GET /api/times` | Patient page | `get_times` |
| `GET /api/bookings` | Bookings page | `get_bookings` |
| `POST /api/bookings` | Patient page | `book_visit` |
| `POST /api/cases` | Doctor page | `set_case` |

## Main logic

- **`get_offer`:** which visit the patient can book, and the first and last day (R2, R3, R5, R6, R15 to R17).
- **`get_times`:** the available times on one day (R7, R9 to R14).
- **`book_visit`:** checks every rule again, even if the page showed the time, then saves the booking. It checks in this order: signed in (M4), upcoming booking (M6), date and time (M7), time already booked (M2).
- **`set_case`:** checks the doctor's input and saves the case (R20, R21).
- **`get_bookings`:** the clinic's bookings on one day, and M10, M11 or M12 (R22 to R27). It only reads. No date in the request means today. An empty date is refused.

**Two patients, one time (R13):** `book_visit` checks and saves in one database transaction. It locks the database for writing before it checks (`BEGIN IMMEDIATE`). A second request waits, then checks again and finds the time booked. So two patients can never get the same time.

## Data

| Table | Columns |
|---|---|
| `patients` | `id`, `name` |
| `cases` | `id`, `patient_id`, `visit_type`, `earliest_return_date` (can be empty) |
| `bookings` | `id`, `patient_id`, `case_id` (empty for a consultation), `visit_type`, `starts_at`, `ends_at` |

- A booking is upcoming until `ends_at`. A case ends when its booking ends (R5).
- A patient has at most one case without a booking. It is the current case, or the next case if they have an upcoming booking (R5, R21).
- Visit types and lengths (R7) are a fixed list in `booking.py`, not a table.

## How to add a feature

1. Write the rules, messages and acceptance criteria in a spec. If a rule is missing, ask. Do not invent it.
2. Add tests to a file in `tests/`, each linked to an AC.
3. Put the rules in `booking.py`. If the data changes, change `database.py` too.
4. Add the request in `server.py`, then show the result on the page.
5. Run all the tests, then update this file.

## Limits

- There is no real sign-in for patients or the doctor. The patient page has a list to choose an invented patient. "No patient chosen" means not signed in (M4). Anyone can open the doctor page and the bookings page, which shows patients' names.
- It runs only on one computer, for a demo.
- The reason is to keep the first version small.
