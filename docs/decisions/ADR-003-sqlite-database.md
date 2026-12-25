# ADR-003: Bookings and cases are saved in a SQLite database

- **Date:** 2026-12-25
- **Status:** Accepted
- **Decided by:** Shaymaa (project owner)

## Context

See [Spec 001](../../specs/001-book-by-case.md) for the booking rules. IDs such as R13 are defined there. See [Architecture](../ARCHITECTURE.md) for the parts, the tables and how a booking is saved.

This decision answers one question: where does the website save bookings and cases?

## Decision

Bookings and cases are saved in a SQLite database, through a small Python server.

## Why

- Bookings must stay after the page is refreshed or the server is stopped.
- The server checks every booking in one place, so two patients can never get the same time (R13).
- SQLite comes with Python, so there is nothing more to install.

## Options we rejected

- **Keep bookings in memory.** We rejected it because they are lost when the program stops.
- **Save bookings in the browser (localStorage).** We rejected it because each browser has its own data, so patients would not see each other's bookings.

## Consequences

**Better:**

- The data stays, and all patients share the same available times.

**Harder:**

- Someone must run the server with Python before opening the website.

**Must be true:**

- Only `src/database.py` talks to SQLite, so we can change the database later.
