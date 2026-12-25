"""Runs the website on this computer only. The rules are in booking.py."""
import json
import os
import traceback
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs

import booking
import database

HOST, PORT = "127.0.0.1", 8000
MAX_BODY = 10_000  # bytes

# The only files the website serves
STATIC = Path(__file__).resolve().parent / "static"
FILES = {
    "/": ("index.html", "text/html"),
    "/index.html": ("index.html", "text/html"),
    "/app.js": ("app.js", "text/javascript"),
    "/doctor.html": ("doctor.html", "text/html"),
    "/doctor.js": ("doctor.js", "text/javascript"),
    "/bookings.html": ("bookings.html", "text/html"),
    "/bookings.js": ("bookings.js", "text/javascript"),
}

# Each request calls one function in booking.py
GET = {
    "/api/patients": lambda db, data, now: booking.list_patients(db),
    "/api/cases": lambda db, data, now: booking.list_cases(),
    "/api/offer": lambda db, data, now: booking.get_offer(db, _patient_id(data), now),
    "/api/times": lambda db, data, now: booking.get_times(
        db, _patient_id(data), data.get("date"), now),
    "/api/bookings": lambda db, data, now: booking.get_bookings(db, data.get("date"), now),
}
POST = {
    "/api/bookings": lambda db, data, now: booking.book_visit(
        db, _patient_id(data), data.get("date"), data.get("time"), now),
    "/api/cases": lambda db, data, now: booking.set_case(
        db, _patient_id(data), data.get("visit_type"), data.get("earliest_return_date"), now),
}


def _patient_id(data):
    """The patient id as a number, or None if it is missing or wrong."""
    text = str(data.get("patient_id"))
    return int(text) if text.isascii() and text.isdigit() and len(text) <= 18 else None


class Site(ThreadingHTTPServer):
    allow_reuse_address = os.name != "nt"  # on Windows, two servers could share one port

    def __init__(self, db_path, port):
        self.db_path = db_path
        super().__init__((HOST, port), Handler)


class Handler(BaseHTTPRequestHandler):
    timeout = 10  # seconds, so a broken request cannot wait forever

    def do_GET(self):
        path, _, query = self.path.partition("?")
        if path in FILES:
            name, kind = FILES[path]
            self._send(200, kind, (STATIC / name).read_bytes())
        elif path in GET:
            # Keep empty values: an empty date is wrong, but no date means today (R22, R27)
            fields = parse_qs(query, keep_blank_values=True)
            data = {key: values[0] for key, values in fields.items()}
            self._answer(GET[path], data)
        else:
            self._send_json(404, {"error": "Not found"})

    def do_POST(self):
        if self.path not in POST:
            return self._send_json(404, {"error": "Not found"})
        data = self._read_json()
        if data is None:
            return self._send_json(400, {"error": "Bad request"})
        self._answer(POST[self.path], data)

    def _answer(self, function, data):
        """Open a database connection for this request, and close it after."""
        try:
            db = database.connect(self.server.db_path)
            try:
                result = function(db, data, datetime.now())
            finally:
                db.close()
        except Exception:
            traceback.print_exc()
            return self._send_json(500, {"error": "Server error"})
        self._send_json(200, result)

    def _read_json(self):
        """The JSON object in the request, or None if it is broken or too big."""
        length = self.headers.get("Content-Length", "")
        if not (length.isascii() and length.isdigit() and len(length) < 10):
            return None
        if int(length) > MAX_BODY:
            return None
        try:
            data = json.loads(self.rfile.read(int(length)))
        except (ValueError, RecursionError):
            return None
        return data if isinstance(data, dict) else None

    def _send_json(self, status, data):
        self._send(status, "application/json", json.dumps(data, ensure_ascii=False).encode())

    def _send(self, status, kind, body):
        self.send_response(status)
        self.send_header("Content-Type", f"{kind}; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


def run(db_path=database.DB_PATH, port=PORT):
    with Site(db_path, port) as site:
        print(f"Patient page: http://{HOST}:{port}/")
        print(f"Doctor page:  http://{HOST}:{port}/doctor.html")
        print(f"Bookings page: http://{HOST}:{port}/bookings.html")
        print("Press Ctrl+C to stop.", flush=True)
        try:
            site.serve_forever()
        except KeyboardInterrupt:
            print("Stopped.")


if __name__ == "__main__":
    run()
