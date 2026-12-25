"""One test for each row in tests-001.md and tests-002.md. Run: python tests/test_booking.py"""
import json
import sys
import tempfile
import threading
import unittest
from datetime import datetime
from pathlib import Path
from unittest import mock
from urllib.request import urlopen

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import booking
import database
import server

NOW = datetime(2026, 12, 26, 10, 0)  # Saturday
MONDAY = "2026-12-28"


class BookingTests(unittest.TestCase):

    def setUp(self):
        # A new, separate database for every test
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.db = database.connect(Path(folder.name) / "test.db")
        self.addCleanup(self.db.close)

    # Helpers

    def patient(self, name, case=None, earliest=None):
        patient_id = database.add_patient(self.db, name)
        if case:
            database.add_case(self.db, patient_id, case, earliest)
        return patient_id

    def patient_with_booking(self, name, case, day, start, end):
        patient_id = database.add_patient(self.db, name)
        case_id = database.add_case(self.db, patient_id, case)
        database.add_booking(self.db, patient_id, case_id, case, f"{day} {start}", f"{day} {end}")
        return patient_id

    def bookings(self):
        rows = database.bookings_between(self.db, "0000", "9999")
        return [(r["patient_id"], r["visit_type"], r["starts_at"], r["ends_at"]) for r in rows]

    def assert_message(self, message, message_id, *values):
        self.assertEqual(message["id"], message_id)
        for value in values:
            self.assertIn(value, message["ar"])
            self.assertIn(value, message["en"])

    def assert_refused(self, patient_id, day, clock, message_id, *values):
        """The booking is refused with this message, and nothing new is booked."""
        before = self.bookings()
        message = booking.book_visit(self.db, patient_id, day, clock, NOW)
        self.assert_message(message, message_id, *values)
        self.assertEqual(self.bookings(), before)

    def assert_case_refused(self, case, earliest):
        """The doctor sees M9, and Patient B still has no case."""
        b = self.patient("Patient B")
        self.assert_message(booking.set_case(self.db, b, case, earliest, NOW), "M9")
        self.assertEqual(database.open_cases(self.db, b), [])

    def offered(self, patient_id, now=NOW):
        return booking.get_offer(self.db, patient_id, now)["visit_type"]

    def times(self, patient_id, day):
        return booking.get_times(self.db, patient_id, day, NOW)["times"]

    # Patient page

    def test_T01_book_cavity(self):
        a = self.patient("Patient A", "cavity")
        message = booking.book_visit(self.db, a, MONDAY, "09:00", NOW)
        self.assert_message(message, "M1", MONDAY, "09:00")
        self.assertIn("cavity", message["en"])
        self.assertIn("علاج تسوس", message["ar"])
        self.assertEqual(self.bookings(), [(a, "cavity", f"{MONDAY} 09:00", f"{MONDAY} 09:45")])

    def test_T02_not_signed_in(self):
        self.assert_refused(None, MONDAY, "09:00", "M4")

    def test_T03_no_case_offers_consultation(self):
        offer = booking.get_offer(self.db, self.patient("Patient B"), NOW)
        self.assertEqual(offer["visit_type"], "consultation")
        self.assert_message(offer["message"], "M5")

    def test_T04_case_offers_only_that_visit(self):
        c = self.patient("Patient C", "tooth extraction")
        self.assertEqual(self.offered(c), "tooth extraction")

    def test_T05_times_before_break(self):
        times = self.times(self.patient("Patient D", "dental implant"), MONDAY)
        self.assertIn("12:00", times)
        self.assertNotIn("12:15", times)

    def test_T06_booking_over_break_refused(self):
        self.assert_refused(self.patient("Patient D", "dental implant"), MONDAY, "12:15", "M7")

    def test_T07_last_time_of_day(self):
        times = self.times(self.patient("Patient A", "cavity"), MONDAY)
        self.assertEqual(times[-1], "16:15")

    def test_T08_no_overlap_in_list(self):
        self.patient_with_booking("Patient E", "cavity", MONDAY, "10:00", "10:45")
        times = self.times(self.patient("Patient A", "cavity"), MONDAY)
        for clock in ("09:15", "10:45"):
            self.assertIn(clock, times)
        for clock in ("09:30", "09:45", "10:00", "10:15", "10:30"):
            self.assertNotIn(clock, times)

    def test_T09_two_patients_one_time(self):
        a = self.patient("Patient A", "cavity")
        f = self.patient("Patient F", "cavity")
        self.assertIn("11:00", self.times(a, MONDAY))
        self.assertIn("11:00", self.times(f, MONDAY))
        self.assert_message(booking.book_visit(self.db, a, MONDAY, "11:00", NOW), "M1")
        self.assert_refused(f, MONDAY, "11:00", "M2")
        self.assertEqual([row[0] for row in self.bookings()], [a])

    def test_T10_friday_closed(self):
        a = self.patient("Patient A", "cavity")
        result = booking.get_times(self.db, a, "2027-01-01", NOW)
        self.assertEqual(result["times"], [])
        self.assert_message(result["message"], "M3")

    def test_T11_two_hours_notice(self):
        times = self.times(self.patient("Patient B"), "2026-12-26")
        self.assertIn("12:00", times)
        self.assertNotIn("11:45", times)

    def test_T12_days_with_earliest_return_date(self):
        g = self.patient("Patient G", "cavity", "2027-01-10")
        offer = booking.get_offer(self.db, g, NOW)
        self.assertEqual((offer["first_day"], offer["last_day"]), ("2027-01-10", "2027-02-09"))

    def test_T13_days_for_consultation(self):
        offer = booking.get_offer(self.db, self.patient("Patient B"), NOW)
        self.assertEqual((offer["first_day"], offer["last_day"]), ("2026-12-26", "2027-01-25"))

    def test_T14_one_upcoming_booking(self):
        h = self.patient_with_booking("Patient H", "cavity", MONDAY, "09:00", "09:45")
        self.assert_refused(h, "2026-12-29", "10:00", "M6", MONDAY, "09:00")

    def test_T15_case_ends_after_visit(self):
        i = self.patient_with_booking("Patient I", "cavity", "2026-12-24", "09:00", "09:45")
        self.assertEqual(self.offered(i), "consultation")

    def test_T16_not_on_a_step(self):
        self.assert_refused(self.patient("Patient A", "cavity"), MONDAY, "09:10", "M7")

    def test_T17_nasty_empty_date(self):
        self.assert_refused(self.patient("Patient A", "cavity"), "", "09:00", "M7")

    def test_T18_nasty_date_does_not_exist(self):
        self.assert_refused(self.patient("Patient A", "cavity"), "2026-02-30", "09:00", "M7")

    def test_T19_date_in_the_past(self):
        self.assert_refused(self.patient("Patient A", "cavity"), "2026-12-24", "09:00", "M7")

    def test_T20_nasty_date_abc(self):
        self.assert_refused(self.patient("Patient A", "cavity"), "abc", "09:00", "M7")

    def test_T21_nasty_time_500_characters(self):
        self.assert_refused(self.patient("Patient A", "cavity"), MONDAY, "9" * 500, "M7")

    def patient_j_with_next_case(self):
        j = self.patient_with_booking("Patient J", "cavity", "2026-12-26", "09:30", "10:15")
        booking.set_case(self.db, j, "tooth extraction", None, NOW)
        return j

    def test_T22_next_case_not_started(self):
        j = self.patient_j_with_next_case()
        self.assert_refused(j, MONDAY, "09:00", "M6", "2026-12-26", "09:30")

    def test_T23_next_case_started(self):
        j = self.patient_j_with_next_case()
        self.assertEqual(self.offered(j, datetime(2026, 12, 26, 10, 15)), "tooth extraction")

    def test_T31_booking_in_break_refused(self):
        self.assert_refused(self.patient("Patient D", "dental implant"), MONDAY, "13:00", "M7")

    def test_T32_open_page_with_upcoming_booking(self):
        h = self.patient_with_booking("Patient H", "cavity", MONDAY, "09:00", "09:45")
        offer = booking.get_offer(self.db, h, NOW)
        self.assert_message(offer["message"], "M6", MONDAY, "09:00")
        self.assertIsNone(offer["visit_type"])

    # Doctor page

    def test_T24_doctor_sets_case(self):
        b = self.patient("Patient B")
        self.assert_message(booking.set_case(self.db, b, "tooth extraction", None, NOW), "M8")
        self.assertEqual(self.offered(b), "tooth extraction")

    def test_T25_new_case_replaces_case(self):
        a = self.patient("Patient A", "cavity")
        booking.set_case(self.db, a, "dental implant", None, NOW)
        self.assertEqual(self.offered(a), "dental implant")

    def test_T26_no_case_chosen(self):
        self.assert_case_refused("", None)

    def test_T27_nasty_return_date_does_not_exist(self):
        self.assert_case_refused("cavity", "2026-02-30")

    def test_T28_return_date_in_the_past(self):
        self.assert_case_refused("cavity", "2026-12-24")

    def test_T29_second_next_case_replaces_first(self):
        h = self.patient_with_booking("Patient H", "cavity", MONDAY, "09:00", "09:45")
        before = self.bookings()
        booking.set_case(self.db, h, "tooth extraction", None, NOW)
        booking.set_case(self.db, h, "dental implant", None, NOW)
        saved = [case["visit_type"] for case in database.open_cases(self.db, h)]
        self.assertEqual(saved, ["dental implant"])
        self.assertEqual(self.bookings(), before)

    def test_T30_return_date_today(self):
        b = self.patient("Patient B")
        message = booking.set_case(self.db, b, "tooth extraction", "2026-12-26", NOW)
        self.assert_message(message, "M8")
        saved = [(c["visit_type"], c["earliest_return_date"])
                 for c in database.open_cases(self.db, b)]
        self.assertEqual(saved, [("tooth extraction", "2026-12-26")])

    def test_T33_no_patient_chosen(self):
        b = self.patient("Patient B")
        self.assert_message(booking.set_case(self.db, None, "cavity", None, NOW), "M9")
        self.assertEqual(database.open_cases(self.db, b), [])


class ClinicBookingsTests(unittest.TestCase):
    """Tests 002: the clinic's bookings for one day."""

    TODAY = "2026-12-26"
    FRIDAY = "2027-01-01"

    # The same clean database and helpers as in the tests above
    setUp = BookingTests.setUp
    patient_with_booking = BookingTests.patient_with_booking
    bookings = BookingTests.bookings
    assert_message = BookingTests.assert_message

    def consultation(self, name, day, start, end):
        patient_id = database.add_patient(self.db, name)
        database.add_booking(self.db, patient_id, None, "consultation",
                             f"{day} {start}", f"{day} {end}")

    def shown(self, day):
        """What the page gets for this day. None means no date was chosen."""
        return booking.get_bookings(self.db, day, NOW)

    def assert_rows(self, result, *rows):
        self.assertEqual([(b["start"], b["end"], b["patient"], b["visit_type_ar"], b["visit_type"])
                          for b in result["bookings"]], list(rows))

    def assert_date_refused(self, day):
        self.consultation("Patient E", self.TODAY, "09:00", "09:30")
        result = self.shown(day)
        self.assert_message(result["message"], "M12")
        self.assert_rows(result)

    def page(self, name):
        return (server.STATIC / name).read_text(encoding="utf-8")

    def test_T34_opens_on_today_in_time_order(self):
        self.patient_with_booking("Patient F", "cavity", self.TODAY, "11:00", "11:45")
        self.consultation("Patient E", self.TODAY, "09:00", "09:30")
        result = self.shown(None)
        self.assertEqual(result["date"], self.TODAY)
        self.assert_rows(result,
                         ("09:00", "09:30", "Patient E", "استشارة", "consultation"),
                         ("11:00", "11:45", "Patient F", "علاج تسوس", "cavity"))
        self.assertIsNone(result["message"])

    def test_T35_past_day(self):
        self.patient_with_booking("Patient G", "dental implant", "2026-12-24", "14:00", "15:00")
        self.consultation("Patient E", self.TODAY, "09:00", "09:30")
        self.assert_rows(self.shown("2026-12-24"),
                         ("14:00", "15:00", "Patient G", "زراعة سن", "dental implant"))

    def test_T36_no_bookings(self):
        self.consultation("Patient E", self.TODAY, "09:00", "09:30")
        result = self.shown(MONDAY)
        self.assert_message(result["message"], "M10")
        self.assert_rows(result)

    def test_T37_closed_day(self):
        result = self.shown(self.FRIDAY)
        self.assert_message(result["message"], "M11")
        self.assert_rows(result)

    def test_T38_closed_day_with_booking(self):
        self.consultation("Patient E", self.FRIDAY, "09:00", "09:30")
        result = self.shown(self.FRIDAY)
        self.assert_message(result["message"], "M11")
        self.assert_rows(result, ("09:00", "09:30", "Patient E", "استشارة", "consultation"))

    def test_T39_nasty_empty_date(self):
        self.assert_date_refused("")

    def test_T40_nasty_date_does_not_exist(self):
        self.assert_date_refused("2026-02-30")

    def test_T41_nasty_date_abc(self):
        self.assert_date_refused("abc")

    def test_T42_nasty_date_500_characters(self):
        self.assert_date_refused("9" * 500)

    def test_T43_nasty_empty_date_to_real_server(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = Path(folder.name) / "server.db"
        with mock.patch.object(server.Handler, "log_message"), server.Site(path, 0) as site:
            threading.Thread(target=site.serve_forever, daemon=True).start()
            try:
                url = f"http://{server.HOST}:{site.server_port}/api/bookings?date="
                with urlopen(url, timeout=10) as response:
                    result = json.load(response)
            finally:
                site.shutdown()
        self.assert_message(result["message"], "M12")
        self.assert_rows(result)

    def test_T44_only_shows(self):
        self.consultation("Patient E", self.TODAY, "09:00", "09:30")
        before = self.bookings()
        self.assertEqual(len(self.shown(None)["bookings"]), 1)
        self.assertEqual(self.bookings(), before)
        page = (self.page("bookings.html") + self.page("bookings.js")).lower()
        for word in ("<form", "<button", "method:", "post"):
            self.assertNotIn(word, page)

    def test_T45_link_only_on_doctor_page(self):
        self.assertIn('href="/bookings.html"', self.page("doctor.html"))
        self.assertNotIn("bookings.html", self.page("index.html") + self.page("app.js"))


if __name__ == "__main__":
    unittest.main()
