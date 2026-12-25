# Tests 002: See the clinic's bookings for one day

Spec: [specs/002-clinic-bookings.md](../specs/002-clinic-bookings.md). The message IDs (M10 to M12) are defined there.

## Setup for every test

- "Now" is fixed: Saturday 2026-12-26, 10:00. Only T43 uses the real clock, because it goes through the real server. Its result does not depend on the time.
- Unless the test says otherwise, there are no bookings.
- All patients are invented.
- Start each test from a clean state. Bookings from one test do not stay for the next one.
- "Actual" and "Pass/fail" stay empty until we run the code.

## Tests

| ID | AC | Exact input | Expected result | Actual | Pass/fail |
|---|---|---|---|---|---|
| T34 | AC21 | Patient F has a "cavity" booking on `2026-12-26` from `11:00` to `11:45`. Saved after it: Patient E, consultation, `2026-12-26` from `09:00` to `09:30`. Opens the bookings page, with no date chosen. | Shows 2026-12-26. Patient E is first, then Patient F, with start, end and both visit names. The number is 2. No message. | Showed 2026-12-26: 09:00 to 09:30 Patient E (استشارة / consultation), then 11:00 to 11:45 Patient F (علاج تسوس / cavity). 2 bookings. No message. | Pass |
| T35 | AC22 | Patient G had a "dental implant" booking on `2026-12-24` from `14:00` to `15:00`. Patient E has a consultation on `2026-12-26` from `09:00` to `09:30`. Chooses date `2026-12-24`. | Shows only Patient G's booking. The number is 1. | Showed 2026-12-24: 14:00 to 15:00 Patient G (زراعة سن / dental implant). 1 booking. No message. | Pass |
| T36 | AC23 | Patient E has a consultation on `2026-12-26` from `09:00` to `09:30`. Chooses date `2026-12-28` (Monday). | No bookings in the list. Shows M10. | Showed 2026-12-28: 0 bookings. Showed M10. | Pass |
| T37 | AC24 | Chooses date `2027-01-01` (Friday). | No bookings in the list. Shows M11, not M10. | Showed 2027-01-01: 0 bookings. Showed M11. | Pass |
| T38 | AC25 | Patient E has a consultation on `2027-01-01` (Friday) from `09:00` to `09:30`. Chooses date `2027-01-01`. | Shows M11 and Patient E's booking. The number is 1. | Showed 2027-01-01: 09:00 to 09:30 Patient E (استشارة / consultation). 1 booking. Showed M11. | Pass |
| T39 **(nasty input)** | AC26 | Patient E has a consultation on `2026-12-26` from `09:00` to `09:30`. Sends an empty date (`""`). | No bookings in the answer. Shows M12. | No bookings in the answer. Showed M12. | Pass |
| T40 **(nasty input)** | AC26 | Same booking as T39. Sends date `2026-02-30` (does not exist). | No bookings in the answer. Shows M12. | No bookings in the answer. Showed M12. | Pass |
| T41 **(nasty input)** | AC26 | Same booking as T39. Sends date `abc`. | No bookings in the answer. Shows M12. | No bookings in the answer. Showed M12. | Pass |
| T42 **(nasty input)** | AC26 | Same booking as T39. Sends a date of 500 characters (the digit `9` repeated 500 times). | No bookings in the answer. Shows M12. | No bookings in the answer. Showed M12. | Pass |
| T43 **(nasty input)** | AC26 | Sends an empty date to the real server: `GET /api/bookings?date=`. | The server does not use today instead. Shows M12. | No bookings in the answer. Showed M12. | Pass |
| T44 | AC27 | Same booking as T39. Opens the bookings page. Then looks for a form, a button or a sent change in `bookings.html` and `bookings.js`. | The saved bookings do not change. The page has no form, no button and sends no change. | Showed 1 booking. The saved bookings did not change. Found no form, no button and no sent change. | Pass |
| T45 | AC28 | Looks for a link to `/bookings.html` in the doctor page and in the patient page (HTML and JS). | The doctor page has the link. The patient page does not. | Found the link in the doctor page. Did not find it in the patient page. | Pass |
