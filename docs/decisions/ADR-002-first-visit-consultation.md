# ADR-002: The first visit is always a consultation

- **Date:** 2026-12-25
- **Status:** Accepted
- **Decided by:** Shaymaa (project owner)

## Context

See [The problem](../PRODUCT.md#the-problem) in the product document. Words such as "consultation", "case" and "visit length" are defined in the [Glossary](../PRODUCT.md#glossary).

[ADR-001](ADR-001-doctor-sets-case.md) says who sets the patient's case. This decision answers the next question: what can a patient book before they have a case?

## Decision

The patient's first visit is always a consultation. The patient cannot book a treatment before it.

If the doctor has not set a case for the patient, the website offers only a consultation.

## Why

- The doctor must examine the patient before setting their case, so there is no case before the consultation.
- Without a case, the website does not know how much time to book.
- A consultation has a fixed length, so a new patient can book it without a case.

## Options we rejected

- **A new patient books a treatment directly, for example an extraction.** We rejected it because no doctor has examined them, so they may book the wrong treatment and the wrong visit length.
- **The patient answers questions on the website, and the website suggests a case.** We rejected it because this is a diagnosis, and only the doctor does that. See [What is NOT our goal](../PRODUCT.md#what-is-not-our-goal).

## Consequences

**Better:**

- Every treatment is booked after an examination, so the case and the visit length are right.
- A new patient has one clear choice: a consultation.

**Harder:**

- The patient usually must come at least two times, even if they already know what they need. The exception is when the doctor can treat them in the time left in the consultation.

**Must be true:**

- The consultation has a fixed visit length.
- The website knows if the doctor has set a case for the patient.
