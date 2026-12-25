# Spec 002: See the clinic's bookings for one day

Decisions: [ADR-003](../docs/decisions/ADR-003-sqlite-database.md)

The booking rules are in [Spec 001](001-book-by-case.md). IDs up to R21, M9 and AC20 are defined there. Words such as "consultation" and "case" are in the [Glossary](../docs/PRODUCT.md#glossary).

## North Star

See the [North Star](../docs/PRODUCT.md#north-star) in the product document. This spec covers what the clinic sees after patients book.

## User stories

- **US6:** As a doctor, I want to see the bookings for a day in time order, so that I know who is coming and for which visit.
- **US7:** As a clinic secretary, I want to see the bookings for any day, so that I can follow up on them.

## Business rules

- **R22:** The bookings page opens on today. The user can choose any other day, also a past one.
- **R23:** The page shows all the bookings of the chosen day in order of start time, and the number of bookings. For each booking it shows the start, the end, the patient's name and the visit type in Arabic and English (names in R7).
- **R24:** The page only shows. Nothing can be added, changed or cancelled on it.
- **R25:** If the clinic is open that day (R9) and there are no bookings, the page shows M10.
- **R26:** If the clinic is closed that day (R9), the page shows M11. If that day still has bookings, the page shows M11 and the bookings as in R23.
- **R27:** A date that is empty, does not exist or is not in the format in R19 is refused. The page clears the old list and shows M12.
- **R28:** The doctor page has a link to the bookings page. The patient page does not.

Messages, dates and times follow R18 and R19.

## Exact messages

**M10. No bookings on this day**
- AR: لا توجد حجوزات في هذا اليوم.
- EN: There are no bookings on this day.

**M11. The clinic is closed on this day**
- AR: العيادة مغلقة في هذا اليوم.
- EN: The clinic is closed on this day.

**M12. Empty or wrong date**
- AR: الرجاء اختيار تاريخ صحيح.
- EN: Please choose a valid date.

## Acceptance criteria

In these examples, today is Saturday 2026-12-26 and the time is 10:00. Unless the example says otherwise, there are no bookings.

- **AC21 (R22, R23):** Given Patient F booked a "cavity" visit today from 11:00 to 11:45, and after that Patient E booked a consultation today from 09:00 to 09:30, when the doctor opens the bookings page, then it shows 2026-12-26, Patient E first (09:00, 09:30, استشارة / Consultation), then Patient F (11:00, 11:45, علاج تسوس / Cavity), and the number 2.
- **AC22 (R22, R23):** Given Patient G had a "dental implant" visit on Thursday 2026-12-24 from 14:00 to 15:00, when the secretary chooses 2026-12-24, then the page shows that booking and the number 1.
- **AC23 (R25, M10):** Given no bookings on Monday 2026-12-28, when the secretary chooses that day, then the page shows M10.
- **AC24 (R26, M11):** Given no bookings on Friday 2027-01-01, when the secretary chooses that day, then the page shows M11, and not M10.
- **AC25 (R26, M11):** Given the database has a consultation for Patient E on Friday 2027-01-01 from 09:00 to 09:30, when the secretary chooses that day, then the page shows M11, that booking and the number 1.
- **AC26 (R27, M12):** Given the page shows a booking for Patient E today, when an empty date, a date that does not exist (for example 2026-02-30) or a date in the wrong format (for example "abc") is sent, then the old list is cleared and the page shows M12.
- **AC27 (R24):** Given Patient E has a booking today, when the doctor opens the bookings page, then nothing on it can add, change or cancel a booking.
- **AC28 (R28):** Given the doctor page and the patient page, when each one is opened, then only the doctor page has a link to the bookings page.

## Out of scope

- Sign-in. As with the doctor page in [Spec 001](001-book-by-case.md#out-of-scope), anyone who knows the address can open this page in the demo.
- Phone numbers.
- Reminders.
- Changing or cancelling a booking.
- Printing.
- The admin's part.

See also [What is NOT our goal](../docs/PRODUCT.md#what-is-not-our-goal).

## Open questions

None.
