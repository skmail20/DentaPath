# DentaPath: Product

## The problem

- A patient books an appointment, but when they arrive at the clinic they have to wait extra time that is not reasonable, sometimes one or two hours.
- Sometimes clinics ask the person to come in person to confirm their booking.
- Sometimes the patient needs follow-up visits, for example after a temporary filling or a dental implant. The clinic is not always in contact to remind them, and some people forget.

## The users

- **Patient:** books on the website. Later, the patient will also get reminders before the appointment and for follow-up visits. Reminders are planned, but not built yet: see [Status](../STATUS.md#next).
- **Clinic secretary:** sees the clinic's bookings for a day ([Spec 002](../specs/002-clinic-bookings.md)), follows up on them, and reminds patients, for example by calling them on the day of the appointment.
- **Doctor:** sees the clinic's bookings for a day ([Spec 002](../specs/002-clinic-bookings.md)). When a patient needs to come back, the doctor sets the patient's case and the earliest return date, if needed. The patient then chooses the day and an available time.
- **Admin:** will manage the website. This part is planned, but not built yet: there is no admin page. See [Status](../STATUS.md#next).

## North Star

A patient can book the right visit for their case and get a confirmed time without going to the clinic.

## Glossary

- **Consultation:** the visit a patient books when they have no case. It is always the first visit, and it can happen again after a case ends.
- **Case:** what the patient needs treatment for, for example a tooth extraction, a cavity, a temporary filling or a dental implant. The doctor sets it.
- **Earliest return date:** the first day the patient can choose. The doctor can set it with the case. It is not an appointment. The patient still chooses the day and the time.
- **Follow-up visit:** any visit after the consultation, booked based on the patient's case.
- **Visit length:** how much time a visit needs. Each case has its own visit length on the website.
- **Available time:** a time that nobody has booked and that is long enough for the visit.
- **Confirmed booking:** an appointment the website has confirmed, without the patient going to the clinic.
- **Reminder:** a message or call to the patient about an appointment or about coming back.

## What is NOT our goal

DentaPath will not:

- Take online payments.
- Diagnose patients or give medical advice. Only the doctor does that.
- Store the patient's dental history, full medical records or X-rays. The clinic keeps these outside the website.
