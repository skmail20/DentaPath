---
name: daily-bookings-report
description: Shows the clinic secretary a short report of DentaPath bookings for one day - a table in time order, the number of bookings, and the free time left. Use when someone asks for the bookings, appointments or schedule of a day, for example "today's bookings", "who is coming tomorrow?", "bookings for 2026-12-28", "تقرير حجوزات اليوم" or "مواعيد بكرا". If no date is given, it uses today. It only reads. Do not use it to add, change or cancel a booking.
---

# Daily bookings report

## Rules

- Only read. Never add, change or delete anything in the database.
- Read the database only through `src/database.py` (see [ADR-003](../../../docs/decisions/ADR-003-sqlite-database.md)). Do not write your own SQL.
- Never invent a booking or a patient. If something is missing, say so.

## Steps

1. **Find the day.** If the user gave no date, use today. If the date is not clear or does not exist, ask. Do not guess.

2. **Read the rules you need.** Read only R7 and R9 to R11 in [the spec](../../../specs/001-book-by-case.md): visit types, visit lengths, working days, working hours and the break. Do not use these numbers from memory.

3. **Get the bookings.** Run this from the project folder. Replace `DAY` with the date, like `2026-12-28`, or with nothing for today.

   ```
   python -X utf8 -B -c "
   import sys
   from datetime import date, datetime
   sys.path.insert(0, 'src')
   import database
   day = date.fromisoformat('DAY' or str(date.today()))
   if not database.DB_PATH.exists():
       sys.exit('NO DATABASE')
   db = database.connect()
   names = {p['id']: p['name'] for p in database.list_patients(db)}
   rows = database.bookings_between(db, f'{day} 00:00', f'{day} 24:00')
   print(day, day.strftime('%A'), '| now:', datetime.now().strftime('%Y-%m-%d %H:%M'))
   for b in rows:
       print(b['starts_at'][11:], b['ends_at'][11:], names.get(b['patient_id'], 'NAME MISSING'), b['visit_type'], sep=' | ')
   print('bookings in database:', len(rows))
   db.close()
   "
   ```

4. **If it prints `NO DATABASE`, stop.** Do not create the file, and do not run any command to create it. Tell the user that `dentapath.db` does not exist, and that they can add the demo data with `python src/seed.py` (see [README](../../../README.md)).

5. **Work out the free time.** Take the working hours, without the break, and remove the booked times. If the day is today, count only from "now". If the day has passed, write "This day has passed" instead.

6. **Write the report** in the user's language, in this shape:

   ```
   Bookings for [date], [day name]

   | Start | End | Patient | Visit type |
   |---|---|---|---|

   Bookings: [number]
   Free time left: [total] ([each free period, start to end])
   ```

   - **Clinic closed that day (R9):** say so clearly, and leave out the free time. If the database still has bookings for that day, show them and say that this looks wrong.
   - **No bookings:** write "There are no bookings on this day" instead of the table.
   - **`NAME MISSING`:** write "name missing" in the table, and tell the user.
   - **A visit that does not match its length in R7, or is outside the working hours:** show it as it is, and tell the user.

7. **Check before you send.** Count the rows in your table. It must be the same as "bookings in database". If it is not, fix the table. End the report with: `Check: [rows] rows in the table, [number] bookings in the database.`
