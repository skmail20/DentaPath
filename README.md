# DentaPath

A small website for patients of a dental clinic. A patient books the right visit for their case, on a day they choose and at an available time. The doctor sets the case. The doctor and the secretary can see the clinic's bookings for one day.

This is a demo. It runs only on your computer, all patients are invented, and there is no real sign-in.

You need only Python 3. There is nothing else to install. Run every command from this folder.

## 1. Add the demo data

    python src/seed.py

This creates `dentapath.db` with Patients A to H and a few bookings. If the database already has patients, nothing changes.

To start again with new demo data, stop the website, delete `dentapath.db`, and run the command again. This deletes every booking you made.

## 2. Start the website

    python src/server.py

- Patient page: <http://127.0.0.1:8000/>
- Doctor page: <http://127.0.0.1:8000/doctor.html>
- Bookings page: <http://127.0.0.1:8000/bookings.html>

Press Ctrl+C to stop it.

## 3. Run the tests

    python tests/test_booking.py -v

The tests use their own temporary database. They do not change `dentapath.db`.

## Read more

- [What we build](docs/PRODUCT.md)
- Rules, messages and acceptance criteria: [Spec 001, book by case](specs/001-book-by-case.md) and [Spec 002, clinic bookings](specs/002-clinic-bookings.md)
- Tests and results: [tests 001](tests/tests-001.md) and [tests 002](tests/tests-002.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Status](STATUS.md)
