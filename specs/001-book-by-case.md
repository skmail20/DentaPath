# Spec 001: Book a visit by case

Decisions: [ADR-001](../docs/decisions/ADR-001-doctor-sets-case.md), [ADR-002](../docs/decisions/ADR-002-first-visit-consultation.md), [ADR-003](../docs/decisions/ADR-003-sqlite-database.md)

Words such as "case", "consultation", "visit length" and "earliest return date" are defined in the [Glossary](../docs/PRODUCT.md#glossary).

## North Star

See the [North Star](../docs/PRODUCT.md#north-star) in the product document. This spec covers the booking itself: the right visit, on a day the patient chooses, at an available time.

## User stories

- **US1:** As a new patient, I want to book a consultation, so that the doctor can examine me and set my case.
- **US2:** As a patient with a case, I want to book the visit for my case, so that the booked time is long enough for it.
- **US3:** As a patient, I want to choose the day and an available time, so that the visit suits my schedule.
- **US4:** As a patient, I want to see that my booking is confirmed, so that I do not have to go to the clinic to confirm it.
- **US5:** As a doctor, I want to set an earliest return date with the case, so that the patient does not book too early.

## Business rules

### Who can book, and what

- **R1:** The patient must be signed in before booking, so the website knows who they are and which case they have. A visitor who is not signed in cannot book.
- **R2:** If the patient has no case, the website offers only a consultation.
- **R3:** If the patient has a case, the website offers only the visit for that case. They cannot choose a consultation instead.
- **R4:** A patient can have only one case at a time.
- **R5:** A case is for one visit. It ends when the visit time has passed, even if the patient did not come. After that, R2 applies until the doctor sets a new case. If the doctor sets the next case before the visit time has passed, the new case starts when the visit time ends. The patient can book it only after that.
- **R6:** A patient can have only one upcoming booking at a time. After that visit time has passed, they can book again. A patient with an upcoming booking who opens the booking page sees M6, and no visit is offered.

### Visit length

- **R7:** Each visit type has one visit length. These are the only visit types at the start:

| Visit type | Arabic name | Visit length |
|---|---|---|
| Consultation | استشارة | 30 minutes |
| Temporary filling | حشوة مؤقتة | 30 minutes |
| Cavity | علاج تسوس | 45 minutes |
| Tooth extraction (simple extraction) | خلع سن | 45 minutes |
| Dental implant (one implant) | زراعة سن | 60 minutes |

These numbers are estimates. See Open questions.

- **R8:** A consultation is always booked as a normal 30-minute consultation. The website does not promise a treatment in it.

### Days and times

- **R9:** The clinic works Saturday to Thursday, from 09:00 to 17:00. Friday is closed.
- **R10:** The break is from 13:00 to 14:00. A visit cannot overlap it. A visit must end at or before 13:00, or start at or after 14:00.
- **R11:** A visit must end at or before 17:00.
- **R12:** Visits can start every 15 minutes (09:00, 09:15, 09:30 and so on).
- **R13:** There is one doctor, so only one patient can be treated at a time. Two visits cannot overlap.
- **R14:** A patient can book for today, but at least 2 hours before the visit starts.
- **R15:** The earliest return date is optional. If it is in the future, it is the first day the patient can choose. If there is none, or it has passed, the first day is today.
- **R16:** The last day the patient can choose is 30 days after the first day in R15.
- **R17:** A consultation has no earliest return date, so it can be booked from today up to 30 days ahead.

### Messages

- **R18:** The website shows every message in both languages together: Arabic first, then English. There is no language button.
- **R19:** In both languages, the date is written like 2026-12-28 and the time like 09:00 (24 hours).

### Doctor page

- **R20:** On the doctor page, the doctor chooses a patient and sets one case from R7 (not a consultation), with an optional earliest return date. A date in the past is refused. Today is allowed. If the doctor saves without choosing a patient, nothing is saved and M9 is shown.
- **R21:** If the patient already has a case and no upcoming booking, the new case replaces it. If the patient has an upcoming booking, the new case is the next case (see R5). If the doctor sets a next case twice, the second one replaces the first.

## Exact messages

**M1. Booking confirmed**
- AR: تم تأكيد حجزك: [نوع الزيارة] يوم [التاريخ] الساعة [الوقت].
- EN: Your booking is confirmed: [visit type] on [date] at [time].

**M2. Another patient booked the time first**
- AR: عذرًا، تم حجز هذا الوقت قبل قليل. الرجاء اختيار وقت آخر.
- EN: Sorry, this time was just booked. Please choose another time.

**M3. No available time on this day**
- AR: لا توجد أوقات متاحة في هذا اليوم. الرجاء اختيار يوم آخر.
- EN: There are no available times on this day. Please choose another day.

**M4. Not signed in**
- AR: الرجاء تسجيل الدخول لحجز موعد.
- EN: Please sign in to book a visit.

**M5. No case**
- AR: يمكنك الآن حجز استشارة فقط. سيحدد الطبيب حالتك بعدها.
- EN: You can book only a consultation now. The doctor will set your case after it.

**M6. Already has an upcoming booking**
- AR: لديك حجز قادم يوم [التاريخ] الساعة [الوقت]. لتغييره، الرجاء الاتصال بالعيادة.
- EN: You already have an upcoming booking on [date] at [time]. To change it, please call the clinic.

**M7. The day or time breaks a booking rule, for example during the break**
- AR: هذا الوقت غير متاح. الرجاء اختيار وقت من القائمة.
- EN: This time is not available. Please choose a time from the list.

**M8. Case saved**
- AR: تم حفظ حالة المريض.
- EN: The patient's case is saved.

**M9. Wrong input on the doctor page**
- AR: الرجاء اختيار حالة وتاريخ صحيح.
- EN: Please choose a case and a valid date.

## Acceptance criteria

In these examples, today is Saturday 2026-12-26 and the time is 10:00. Unless the example says otherwise, the patient is signed in, has no upcoming booking, and nobody else has booked.

- **AC1 (R3, R7, M1):** Given a patient with the case "cavity", when they book Monday 2026-12-28 at 09:00, then the website books 09:00 to 09:45 and shows M1.
- **AC2 (R1, M4):** Given a visitor who is not signed in, when they try to book, then nothing is booked and the website shows M4.
- **AC3 (R2, M5):** Given a patient with no case, when they open the booking page, then the website offers only a consultation and shows M5.
- **AC4 (R3):** Given a patient with the case "tooth extraction", when they open the booking page, then the website offers only the tooth extraction visit, and no consultation.
- **AC5 (R10, M7):** Given a patient with the case "dental implant", when they see the times for Monday 2026-12-28, then 12:00 is in the list and 12:15 is not. If a booking for 12:15 is sent anyway, nothing is booked and the website shows M7.
- **AC6 (R11):** Given a patient with the case "cavity", when they see the times for Monday 2026-12-28, then the last time in the list is 16:15.
- **AC7 (R13):** Given another patient has booked Monday 2026-12-28 from 10:00 to 10:45, when a patient with the case "cavity" sees the times for that day, then 09:15 and 10:45 are in the list, and no time from 09:30 to 10:30 is.
- **AC8 (R13, M2):** Given two patients see the same available time, when both try to book it, then only the first booking is confirmed with M1, and the second patient sees M2.
- **AC9 (R9, M3):** Given a patient, when they choose Friday 2027-01-01, then there are no times to choose and the website shows M3.
- **AC10 (R14):** Given a patient with no case, when they see the times for today, then 12:00 is in the list and 11:45 is not.
- **AC11 (R15, R16):** Given a patient whose case has the earliest return date 2027-01-10, when they choose a day, then the first day they can choose is 2027-01-10 and the last is 2027-02-09.
- **AC12 (R17):** Given a patient with no case, when they choose a day, then the first day they can choose is 2026-12-26 and the last is 2027-01-25.
- **AC13 (R6, M6):** Given a patient with an upcoming booking on Monday 2026-12-28 at 09:00, when they try to book another visit, then nothing is booked and the website shows M6 with that date and time.
- **AC14 (R5, R2):** Given a patient whose "cavity" visit time has passed, and the doctor has not set a new case, when they open the booking page, then the website offers only a consultation, even if they did not come to the visit.
- **AC15 (R12, M7):** Given a patient with the case "cavity", when a booking is sent with a time that is not on a 15-minute step (for example 09:10), an empty date, a date that does not exist (for example 2026-02-30), a date in the past, or a date or time that is not in the right format (for example "abc") or is too long (for example 500 characters), then nothing is booked and the website shows M7.
- **AC16 (R5, R6, M6):** Given a patient with a "cavity" visit today from 09:30 to 10:15, and the doctor sets the next case "tooth extraction" at 10:00, when the patient tries to book at 10:00, then nothing is booked and the website shows M6. When they open the booking page at 10:15, then the website offers only the tooth extraction visit.
- **AC17 (R20, M8):** Given a patient with no case and no upcoming booking, when the doctor sets "tooth extraction" with no earliest return date, or with today's date, then the website shows M8, and the patient's booking page offers only the tooth extraction visit.
- **AC18 (R21):** Given a patient with the case "cavity" and no upcoming booking, when the doctor sets "dental implant", then the patient's booking page offers only the dental implant visit.
- **AC19 (R20, M9):** Given a doctor, when they save with no case, with a date that does not exist (for example 2026-02-30) or with a date in the past, then nothing is saved and the website shows M9.
- **AC20 (R21):** Given a patient with an upcoming "cavity" booking, when the doctor sets the next case "tooth extraction" and then sets "dental implant", then only "dental implant" is saved as the next case, and the upcoming booking does not change.

## Out of scope

- Reminders.
- Sign-in. It will have its own spec. The small demo code uses invented test patients instead of real sign-in.
- Doctor sign-in. In the demo, anyone can open the doctor page.
- Cancelling or changing a booking on the website. For now, the patient calls the clinic.
- Emergency bookings. If the pain is strong and cannot wait, the patient calls the clinic.
- Entering a full treatment plan on the website. The clinic keeps the plan outside the website. The website holds only the next case.

See also [What is NOT our goal](../docs/PRODUCT.md#what-is-not-our-goal).

## Open questions

- **Q1:** What are the real visit lengths? The numbers in R7 are estimates based on online sources, and the temporary filling number is our own estimate. The clinic's doctor must confirm them.
