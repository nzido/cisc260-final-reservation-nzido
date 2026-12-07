import re
import secrets
import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from season import SITES, season_blocks


class FlowStopped(Exception):
    """The browser must finish an earlier step."""


class BookingConflict(Exception):
    """The requested booking cannot be saved."""


@dataclass(frozen=True)
class ClientDetails:
    full_name: str
    phone: str
    zip_code: str
    household_id: str

    def validate(self):
        if not self.full_name or not self.phone:
            raise ValueError("Enter a full name and phone number.")
        if not re.fullmatch(r"[0-9]{5}", self.zip_code):
            raise ValueError("Enter a five-digit ZIP code.")
        if not re.fullmatch(r"HH-[A-Z0-9-]{1,24}", self.household_id):
            raise ValueError("Enter a fictional household ID beginning with HH-, such as HH-MAPLE.")


class ReservationStore:
    def __init__(self, path):
        self.path = Path(path)

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        try:
            with db:
                yield db
        finally:
            db.close()

    def initialize(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        schema = Path(__file__).with_name("schema.sql").read_text()
        with self.connect() as db:
            db.executescript(schema)
            db.executemany("INSERT OR IGNORE INTO location(name, service_day) VALUES (?, ?)", SITES.items())
            db.executemany("""
                INSERT OR IGNORE INTO time_slot(location_id, start_time, end_time)
                VALUES ((SELECT location_id FROM location WHERE name = ?), ?, ?)
            """, season_blocks())

    def start_screening(self, channel):
        token = secrets.token_urlsafe(32)
        with self.connect() as db:
            db.execute("INSERT INTO screening(screening_id, passed, channel) VALUES (?, 1, ?)", (token, channel))
        return token

    def screening(self, token):
        with self.connect() as db:
            return db.execute("SELECT client_id FROM screening WHERE screening_id = ? AND passed = 1", (token,)).fetchone()

    def save_details(self, token, details):
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            screening = db.execute(
                "SELECT client_id FROM screening WHERE screening_id = ? AND passed = 1", (token,)
            ).fetchone()
            if screening is None:
                raise FlowStopped("Pass the simulated screening first.")
            details.validate()
            if screening["client_id"] is not None:
                return  # A repeated form submission keeps the original client.
            db.execute("INSERT OR IGNORE INTO household VALUES (?, ?)", (details.household_id, details.zip_code))
            client = db.execute("""
                INSERT INTO client(household_id, full_name, phone, zip_code) VALUES (?, ?, ?, ?)
            """, (details.household_id, details.full_name, details.phone, details.zip_code))
            db.execute("UPDATE screening SET client_id = ? WHERE screening_id = ?", (client.lastrowid, token))

    def schedule(self, site=None):
        with self.connect() as db:
            return db.execute("""
                SELECT * FROM block_schedule WHERE (? IS NULL OR site = ?) ORDER BY start_time, site
            """, (site, site)).fetchall()

    def book_appointment(self, token, slot_id):
        with self.connect() as db:
            # only one booking can check and take the last spot at a time.
            db.execute("BEGIN IMMEDIATE")
            client = db.execute("""
                SELECT c.client_id, c.household_id, s.channel FROM screening s
                JOIN client c ON c.client_id = s.client_id
                WHERE s.screening_id = ? AND s.passed = 1
            """, (token,)).fetchone()
            if client is None:
                raise FlowStopped("Pass screening and enter your client details first.")

            household = client["household_id"]
            household_booking = db.execute(
                "SELECT appointment_id FROM appointment WHERE household_id = ?", (household,)
            ).fetchone()
            if household_booking is not None:
                raise BookingConflict(
                    "Household already booked. Your household’s original appointment is still reserved."
                )

            block = db.execute(
                "SELECT remaining FROM block_schedule WHERE slot_id = ?", (slot_id,)
            ).fetchone()
            if block is None or block["remaining"] <= 0:
                raise BookingConflict("Block full or unavailable. Choose another time.")

            db.execute("""
                INSERT INTO appointment(household_id, client_id, screening_id, slot_id, booked_by)
                VALUES (?, ?, ?, ?, ?)
            """, (household, client["client_id"], token, slot_id, client["channel"]))

    def confirmation(self, token):
        with self.connect() as db:
            return db.execute("""
                SELECT b.* FROM block_schedule b JOIN appointment a ON a.slot_id = b.slot_id
                WHERE a.screening_id = ?
            """, (token,)).fetchone()
