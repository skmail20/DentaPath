# ADR-001: The doctor sets the case, the patient chooses the time

- **Date:** 2026-12-25
- **Status:** Accepted
- **Decided by:** Shaymaa (project owner)

## Context

See [The problem](../PRODUCT.md#the-problem) and [The users](../PRODUCT.md#the-users) in the product document. Words such as "case", "visit length" and "available time" are defined in the [Glossary](../PRODUCT.md#glossary).

This decision answers two questions: who sets the patient's case, and who chooses the day and time of the visit?

## Decision

The doctor sets the patient's case. The patient chooses the day and an available time.

## Why

**The doctor sets the case because:**

- The patient knows they have pain, but does not know which treatment they need. The doctor knows after the examination.
- Each case has its own visit length. If the patient chooses the wrong case, the booked time will be wrong, and the next patients will wait.

**The patient chooses the day and time because:**

- The patient knows their own schedule best, so they choose a time when they can really come.
- The patient can book and get a confirmed time on the website, without going to the clinic.

The patient can only choose from available times that are long enough for their case.

## Options we rejected

- **The doctor sets the full appointment (day and time).** This was the first idea. We rejected it because the doctor does not know the patient's schedule, so the time may not suit the patient.
- **The patient sets their own case.** We rejected it because the patient may choose the wrong case, and then the visit length will be wrong.

## Consequences

**Better:**

- The visit length fits the case.
- The patient books a time that suits them, without going to the clinic.

**Harder:**

- The patient cannot book a treatment before the doctor sets their case.
- If the doctor forgets to set the case, the patient has to wait.

**Must be true:**

- The doctor sets the case on the website after the consultation.
- Every case has a visit length.
