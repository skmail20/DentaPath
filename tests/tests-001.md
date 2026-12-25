# Tests 001: Book a visit by case

Spec: [specs/001-book-by-case.md](../specs/001-book-by-case.md). The message IDs (M1 to M9) are defined there.

## Setup for every test

- "Now" is fixed: Saturday 2026-12-26, 10:00. Only T23 uses a different time: 10:15 on the same day.
- Unless the test says otherwise, the patient is signed in, has no upcoming booking and no earliest return date, and nobody else has booked.
- All patients are invented.
- Start each test from a clean state. Bookings from one test do not stay for the next one.
- "Actual" and "Pass/fail" stay empty until we run the code.

## Tests

| ID | AC | Exact input | Expected result | Actual | Pass/fail |
|---|---|---|---|---|---|
| T01 | AC1 | Patient A, case "cavity". Books date `2026-12-28`, time `09:00`. | Booked from 09:00 to 09:45. Shows M1 with cavity, 2026-12-28 and 09:00. | | |
| T02 | AC2 | Visitor, not signed in. Sends a booking for date `2026-12-28`, time `09:00`. | Nothing is booked. Shows M4. | | |
| T03 | AC3 | Patient B, no case. Opens the booking page. | Offers only a consultation. Shows M5. | | |
| T04 | AC4 | Patient C, case "tooth extraction". Opens the booking page. | Offers only the tooth extraction visit, and no consultation. | | |
| T05 | AC5 | Patient D, case "dental implant". Opens the times for date `2026-12-28`. | 12:00 is in the list. 12:15 is not. | | |
| T06 | AC5 | Patient D, case "dental implant". Sends a booking for date `2026-12-28`, time `12:15`. | Nothing is booked. Shows M7. | | |
| T07 | AC6 | Patient A, case "cavity". Opens the times for date `2026-12-28`. | The last time in the list is 16:15. | | |
| T08 | AC7 | Patient E already has a booking on `2026-12-28` from `10:00` to `10:45`. Patient A, case "cavity", opens the times for date `2026-12-28`. | 09:15 and 10:45 are in the list. 09:30, 09:45, 10:00, 10:15 and 10:30 are not. | | |
| T09 | AC8 | Patient A and Patient F, both case "cavity", both see `11:00` in the list for date `2026-12-28`. Patient A books `11:00` first. Then Patient F books `11:00`. | Only Patient A's booking is saved. Patient A sees M1. Patient F sees M2. | | |
| T10 | AC9 | Patient A, case "cavity". Chooses date `2027-01-01` (Friday). | There are no times to choose. Shows M3. | | |
| T11 | AC10 | Patient B, no case. Opens the consultation times for date `2026-12-26` (today). | 12:00 is in the list. 11:45 is not. | | |
| T12 | AC11 | Patient G, case "cavity", earliest return date `2027-01-10`. Opens the list of days. | The first day they can choose is 2027-01-10. The last is 2027-02-09. | | |
| T13 | AC12 | Patient B, no case. Opens the list of days. | The first day they can choose is 2026-12-26. The last is 2027-01-25. | | |
| T14 | AC13 | Patient H, case "cavity", already has a booking on `2026-12-28` at `09:00`. Sends another booking for date `2026-12-29`, time `10:00`. | Nothing new is booked. Shows M6 with 2026-12-28 and 09:00. | | |
| T15 | AC14 | Patient I had a "cavity" visit on `2026-12-24` from `09:00` to `09:45` and did not come. The doctor has not set a new case. Opens the booking page. | Offers only a consultation. | | |
| T16 | AC15 | Patient A, case "cavity". Sends a booking for date `2026-12-28`, time `09:10`. | Nothing is booked. Shows M7. | | |
| T17 **(nasty input)** | AC15 | Patient A, case "cavity". Sends a booking with an empty date (`""`), time `09:00`. | Nothing is booked. Shows M7. | | |
| T18 **(nasty input)** | AC15 | Patient A, case "cavity". Sends a booking for date `2026-02-30` (does not exist), time `09:00`. | Nothing is booked. Shows M7. | | |
| T19 | AC15 | Patient A, case "cavity". Sends a booking for date `2026-12-24` (in the past), time `09:00`. | Nothing is booked. Shows M7. | | |
| T20 **(nasty input)** | AC15 | Patient A, case "cavity". Sends a booking for date `abc`, time `09:00`. | Nothing is booked. Shows M7. | | |
| T21 **(nasty input)** | AC15 | Patient A, case "cavity". Sends a booking for date `2026-12-28`, with a time of 500 characters (the digit `9` repeated 500 times). | Nothing is booked. Shows M7. | | |
| T22 | AC16 | Patient J has a "cavity" visit on `2026-12-26` (today) from `09:30` to `10:15`. The doctor sets the next case "tooth extraction" at 10:00. At 10:00, Patient J sends a booking for date `2026-12-28`, time `09:00`. | Nothing new is booked. Shows M6 with 2026-12-26 and 09:30. | | |
| T23 | AC16 | Same patient and same data as T22, but "now" is 10:15. Patient J opens the booking page. | Offers only the tooth extraction visit. | | |
| T24 | AC17 | Patient B, no case. On the doctor page, the doctor chooses Patient B, sets the case "tooth extraction" with no earliest return date, and saves. Then Patient B opens the booking page. | Doctor page shows M8. Booking page offers only the tooth extraction visit. | | |
| T25 | AC18 | Patient A, case "cavity". On the doctor page, the doctor chooses Patient A, sets the case "dental implant" with no earliest return date, and saves. Then Patient A opens the booking page. | Booking page offers only the dental implant visit. | | |
| T26 | AC19 | Patient B, no case. On the doctor page, the doctor chooses Patient B, chooses no case, and saves. | Nothing is saved. Shows M9. Patient B still has no case. | | |
| T27 **(nasty input)** | AC19 | Patient B, no case. On the doctor page, the doctor chooses Patient B, sets the case "cavity" with the earliest return date `2026-02-30` (does not exist), and saves. | Nothing is saved. Shows M9. Patient B still has no case. | | |
| T28 | AC19 | Patient B, no case. On the doctor page, the doctor chooses Patient B, sets the case "cavity" with the earliest return date `2026-12-24` (in the past), and saves. | Nothing is saved. Shows M9. Patient B still has no case. | | |
| T29 | AC20 | Patient H, case "cavity", already has a booking on `2026-12-28` at `09:00`. On the doctor page, the doctor chooses Patient H, sets the case "tooth extraction" and saves. Then the doctor sets the case "dental implant" and saves. | Only "dental implant" is saved as the next case. The booking on 2026-12-28 at 09:00 does not change. | | |
| T30 | AC17 | Patient B, no case. On the doctor page, the doctor chooses Patient B, sets the case "tooth extraction" with the earliest return date `2026-12-26` (today), and saves. | Shows M8. The case is saved. | | |
