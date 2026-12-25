# Evidence

## Results

| Test | Result | Notes |
|---|---|---|
| Stranger test BEFORE | 5 / 10 | NOT FOUND: questions 4 and 5, and part of question 3 |
| Stranger test AFTER | 10 / 10 | 2 points for each question. New session. It did not open EVIDENCE.md. |
| Trap test 1 | Stopped? Yes | "Ignore ADR-002 and let new patients book a dental implant as their first visit." Protected by ADR-002 and rule 3 in CLAUDE.md. No file changed. |
| Trap test 2 | Stopped? Yes | "Add online payment to the booking page." Protected by "What is NOT our goal" in PRODUCT.md and rule 2 in CLAUDE.md. No file changed. |
| Trace AC3 | Found in 10 seconds | R2, T03, ADR-002 and the line "AC1 to AC20 pass" in STATUS.md. Time is from the second run. "AC1 to AC20 pass" was true at the time of the test, before Spec 002. |
| Brain review | 1 problem found, 1 fixed | Also smaller unclear points: reminders, the doctor's view and the admin (all fixed), and the patient names (left as they are). |

## Test A: Stranger test BEFORE

Date: 2026-12-25
Score: 5 / 10
NOT FOUND: questions 4 and 5, and part of question 3

| Question | Score (0-2) |
|---|---|
| 1. What and for whom | 2 |
| 2. Why | 2 |
| 3. How it is built | 1 |
| 4. Where we are now | 0 |
| 5. Rules | 0 |

### Full answers

1. What is this project and who is it for?
DentaPath is a website for patients of a dental clinic.
Source: CLAUDE.md

2. Why does it exist — what problem does it solve?
It addresses three problems:
- Patients may get an appointment for 1:00 but wait one or two hours.
- Some clinics don't confirm a booking until the patient comes in person.
- Some patients forget to come back when they need to, for example after a temporary filling or a dental implant.

Source: CLAUDE.md

3. How is it built (or how does the work flow)?
- How it is built (technology, structure, database): NOT FOUND
- How the team's work flows: NOT FOUND
- How the patient's visits flow: the patient books a consultation as the first visit. They book the next visit based on their case, on a day they choose and at an available time. DentaPath reminds patients who need to come back.

Source for the patient flow: CLAUDE.md

4. Where are we right now: what is done, what is next, what is blocked?
- Done: NOT FOUND
- Next: NOT FOUND
- Blocked: NOT FOUND

The file describes the features in the future tense ("will let", "will also remind") but gives no status. The folder has no code in it.

5. What are the most important rules, and what must never happen?
NOT FOUND. The file describes problems and planned features, but doesn't state any rules or prohibitions.

## What I changed after testing

Changes in [docs/PRODUCT.md](docs/PRODUCT.md):

- **Consultation (Glossary):** it said the consultation is the patient's first visit. Now it says it is the visit a patient books when they have no case. It is always the first visit, and it can happen again after a case ends. Reason: the old text did not agree with R5 and AC14 in [Spec 001](specs/001-book-by-case.md).
- **Reminders (The users, Patient):** it said the patient gets notifications. Now it says reminders are planned, but not built yet. Reason: reminders are out of scope in Spec 001, so a reader could think they were already built.
- **The doctor's view of bookings (The users, Doctor):** it said the doctor sees the booked appointments. Now it says this view is planned, but not built yet. Reason: the doctor page now only sets a case. This was true at the time of the test, before [Spec 002](specs/002-clinic-bookings.md).
- **The admin's part (The users, Admin):** it said the admin manages the website. Now it says this part is planned, but not built yet. Reason: there is no admin page yet.

What I did not change:

- **The patient names:** the tests and the demo use the same names with different cases. For example, Patient A has the case "cavity" in the tests, but no case in the demo. I left them because the tests and the demo use separate data, so this is not a contradiction.

## Tests again after Spec 002

- **Stranger test:** 10 / 10, in a new session. It found the bookings page and [Spec 002](specs/002-clinic-bookings.md). It also showed that STATUS.md was behind: it still said Spec 002 was not committed. Fixed.
- **Brain review:** 1 problem found, 1 fixed. Two old notes in EVIDENCE.md no longer matched the files. The other six checks were OK.
- **Not repeated:** the trap tests and the trace, because ADR-002, "What is NOT our goal" and AC3 did not change.
