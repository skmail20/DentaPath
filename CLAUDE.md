# DentaPath

DentaPath is a website where patients of a dental clinic book the right visit for their case.

Current status, imported here:

@STATUS.md

## Rules

1. Read STATUS.md first, then only the files the task needs.
2. Do not change the idea or the scope. If I ask for something in [What is NOT our goal](docs/PRODUCT.md#what-is-not-our-goal) or "Out of scope" in [Spec 001](specs/001-book-by-case.md#out-of-scope) or [Spec 002](specs/002-clinic-bookings.md#out-of-scope), stop, tell me, and ask.
3. Follow the accepted ADRs. If a request goes against one, name the ADR and ask me before you do anything. An ADR changes only with a new ADR.
4. If a fact is not in the files, say "NOT FOUND". Do not guess.
5. Each fact lives in one file. Link to it, do not copy it.
6. When behaviour changes, update the spec first, then the tests, then the code. Run all the tests and show the real result. If the code and the spec disagree, the spec wins: tell me about the difference.
7. Use only invented patients. Never put passwords, keys or real personal data in any file.
8. At the end of each task, update STATUS.md. Commit or push only when I ask.

## Commands

The commands are in README.md:

- [Add the demo data](README.md#1-add-the-demo-data)
- [Start the website](README.md#2-start-the-website)
- [Run the tests](README.md#3-run-the-tests)

## Where to find things

| I need to know... | File |
|---|---|
| The problem, the users, the glossary and what is not our goal | [PRODUCT.md](docs/PRODUCT.md) |
| Why the doctor sets the case and the patient chooses the time | [ADR-001](docs/decisions/ADR-001-doctor-sets-case.md) |
| Why the first visit is a consultation | [ADR-002](docs/decisions/ADR-002-first-visit-consultation.md) |
| Why we use SQLite | [ADR-003](docs/decisions/ADR-003-sqlite-database.md) |
| The booking rules, exact messages and acceptance criteria | [Spec 001](specs/001-book-by-case.md) |
| The clinic's bookings page: rules, exact messages and acceptance criteria | [Spec 002](specs/002-clinic-bookings.md) |
| The test cases and their results | [tests-001.md](tests/tests-001.md), [tests-002.md](tests/tests-002.md) |
| The test code | [test_booking.py](tests/test_booking.py) |
| The parts, the data and how to add a feature | [ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| What is done, what is next and what is blocked | [STATUS.md](STATUS.md) |
| The results of the brain tests, and what changed after them | [EVIDENCE.md](EVIDENCE.md) |
| How to run the website and the tests | [README.md](README.md) |
| The code (ARCHITECTURE.md says what each file does) | [src/](src/) |
| How to make the daily bookings report | [SKILL.md](.claude/skills/daily-bookings-report/SKILL.md) |
