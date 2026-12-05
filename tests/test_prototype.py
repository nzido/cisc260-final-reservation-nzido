# 12/04/2026
# test_prototype.py — Exercises live VITA pages and isolated SQLite databases in tests/.
# Version: 0.1
# @TwlxsDev
import json
import os
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta
from http.cookiejar import CookieJar
from pathlib import Path
from threading import Barrier
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPCookieProcessor, build_opener

from demo_data import seed_demo

ROOT = Path(__file__).resolve().parents[1]


class Browser:
    def __init__(self, address):
        self.address = address
        self.opener = build_opener(HTTPCookieProcessor(CookieJar()))

    def visit(self, path, form=None):
        body = None if form is None else urlencode(form).encode()
        try:
            response = self.opener.open(self.address + path, body, timeout=10)
        except HTTPError as error:
            response = error
        with response:
            return response.status, response.read().decode()


class PrototypeTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "fictional.sqlite3"
        seed_demo(self.path)
        self.listener = socket.socket()
        self.addCleanup(self.listener.close)
        self.listener.bind(("127.0.0.1", 0))
        self.listener.listen()
        self.address = f"http://127.0.0.1:{self.listener.getsockname()[1]}"
        self.addCleanup(self.stop_server)
        self.start_server()
        self.browser = Browser(self.address)
        self.blocks = json.loads(self.browser.visit("/slots")[1])
        self.first = self.blocks[0]["slot_id"]
        self.other = next(b["slot_id"] for b in self.blocks if b["site"] == "Local library")

    def start_server(self):
        fd = self.listener.fileno()
        self.server = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "main:app", "--fd", str(fd), "--log-level", "warning"],
            cwd=ROOT, env={**os.environ, "VITA_DB": str(self.path)}, pass_fds=(fd,),
        )
        browser = Browser(self.address)
        for _ in range(60):
            if self.server.poll() is not None:
                self.fail("The test server exited during startup.")
            try:
                if browser.visit("/")[0] == 200:
                    return
            except (URLError, TimeoutError):
                time.sleep(.05)
        self.fail("The test server did not start.")

    def stop_server(self):
        if self.server.poll() is None:
            self.server.terminate()
            self.server.wait(timeout=10)

    def scalar(self, sql):
        db = sqlite3.connect(self.path)
        try:
            return db.execute(sql).fetchone()[0]
        finally:
            db.close()

    def screen(self, browser, channel="client"):
        status, body = browser.visit("/screening", {"scenario": "yes", "eligible": "yes", "channel": channel})
        self.assertEqual(status, 200)
        self.assertIn("<h1>Client details</h1>", body)

    def details(self, household):
        return {"full_name": "Taylor Example", "phone": "607-555-0180", "zip_code": "13820", "household_id": household}

    def eligible(self, household, channel="client"):
        browser = Browser(self.address)
        self.screen(browser, channel)
        status, page = browser.visit("/details", self.details(household))
        self.assertEqual(status, 200)
        for choice in ("Book an in-person appointment", "Drop off my documents"):
            self.assertIn(choice, page)
        return browser

    def book(self, browser, slot):
        return browser.visit("/booking", {"slot_id": slot, "site": "Hartwick campus"})

    def test_failed_incomplete_and_direct_entry_stop(self):
        self.assertIn("Simulated screening", self.browser.visit("/")[1])
        for answers in ({"scenario": "yes", "eligible": "no"}, {"scenario": "yes"}, {}):
            self.assertEqual(self.browser.visit("/screening", answers)[0], 403)
            for path in ("/details", "/choices", "/booking", "/drop-off?location=mobile"):
                self.assertEqual(self.browser.visit(path)[0], 403)
            self.assertEqual(self.book(self.browser, self.first)[0], 403)
        self.assertEqual(self.scalar("SELECT COUNT(*) FROM appointment"), 7)

    def test_missing_details_block_both_choices(self):
        self.screen(self.browser)
        for field in ("full_name", "phone", "zip_code", "household_id"):
            form = self.details("HH-MISSING")
            del form[field]
            self.assertEqual(self.browser.visit("/details", form)[0], 422)
            self.assertEqual(self.browser.visit("/choices")[0], 403)
            self.assertEqual(self.browser.visit("/drop-off")[0], 403)
            self.assertEqual(self.book(self.browser, self.first)[0], 403)

    def test_normal_booking_survives_server_restart(self):
        browser = self.eligible("HH-RESTART")
        status, page = self.book(browser, self.first)
        self.assertEqual(status, 200)
        for label in ("Appointment booked", "Hartwick campus", "Mon, Feb 01, 2027", "6:00 PM – 7:00 PM"):
            self.assertIn(label, page)
        self.stop_server()
        self.start_server()
        self.assertIn("Appointment booked", browser.visit("/confirmation")[1])
        self.assertEqual(json.loads(browser.visit("/slots")[1])[0]["remaining"], 0)
        self.assertEqual(self.scalar("SELECT COUNT(*) FROM appointment"), 8)

    def test_partner_takes_eighth_and_stale_ninth_can_rechoose(self):
        partner = self.eligible("HH-EIGHT", "partner")
        client = self.eligible("HH-NINE")
        for browser in (client, partner):
            self.assertIn("1 of 8", browser.visit("/booking")[1])
        self.assertEqual(self.book(partner, self.first)[0], 200)
        self.assertEqual(self.scalar("SELECT booked_by FROM appointment WHERE household_id='HH-EIGHT'"), "partner")
        for path in ("/staff", "/booking"):
            self.assertIn("0 of 8", client.visit(path)[1])
        status, page = self.book(client, self.first)
        self.assertEqual(status, 409)
        self.assertIn("Block full or unavailable. Choose another time.", page)
        self.assertNotIn("Household already booked", page)
        self.assertNotIn(f'name="slot_id" value="{self.first}"', page)
        self.assertEqual(self.scalar("SELECT COUNT(*) FROM appointment"), 8)
        self.assertEqual(self.book(client, self.other)[0], 200)

    def test_household_limit_across_sites_and_channels(self):
        client = self.eligible("HH-SHARED")
        partner = self.eligible("hh-shared", "partner")
        self.assertEqual(self.book(client, self.first)[0], 200)
        status, page = self.book(partner, self.other)
        self.assertEqual(status, 409)
        self.assertIn("Household already booked", page)
        self.assertEqual(self.scalar("SELECT slot_id FROM appointment WHERE household_id='HH-SHARED'"), self.first)
        self.assertEqual(self.scalar("SELECT COUNT(*) FROM appointment"), 8)

    def race(self, requests):
        gate = Barrier(2)

        def submit(request):
            gate.wait(timeout=5)
            return self.book(*request)

        with ThreadPoolExecutor(max_workers=2) as pool:
            return sorted(pool.map(submit, requests))

    def test_concurrent_distinct_households_compete_for_last_spot(self):
        results = self.race([(self.eligible("HH-RACE-A"), self.first),
                             (self.eligible("HH-RACE-B", "partner"), self.first)])
        self.assertEqual([r[0] for r in results], [200, 409])
        self.assertIn("Block full", results[1][1])
        self.assertEqual(self.scalar("SELECT COUNT(*) FROM appointment"), 8)

    def test_concurrent_same_household_competes_across_sites(self):
        results = self.race([(self.eligible("HH-ONE"), self.first),
                             (self.eligible("HH-ONE", "staff"), self.other)])
        self.assertEqual([r[0] for r in results], [200, 409])
        self.assertIn("Household already booked", results[1][1])
        self.assertEqual(self.scalar("SELECT COUNT(*) FROM appointment"), 8)

    def test_drop_off_uses_zero_spots(self):
        browser = self.eligible("HH-DROP")
        before = browser.visit("/slots")[1]
        self.assertIn("Choose your drop-off location", browser.visit("/drop-off")[1])
        for location, text in (("hartwick", "GOL 221, Monday and Tuesday 2–4 p.m. and Thursday 10 a.m.–4 p.m."),
                               ("mobile", "Call 607-555-0142 ahead of time.")):
            status, body = browser.visit("/drop-off?location=" + location)
            self.assertEqual(status, 200)
            self.assertIn(text, body)
            self.assertIn("VITA staff will prepare your return and call you when it is ready for pickup.", body)
            self.assertEqual(browser.visit("/slots")[1], before)
            self.assertEqual(self.scalar("SELECT COUNT(*) FROM appointment"), 7)

    def test_sqlite_enforces_both_rules_on_direct_insert(self):
        self.assertEqual(self.book(self.eligible("HH-EIGHT"), self.first)[0], 200)
        self.eligible("HH-NINE")
        insert = """
            INSERT INTO appointment(household_id, client_id, screening_id, slot_id, booked_by)
            SELECT c.household_id, c.client_id, s.screening_id, ?, s.channel
            FROM client c JOIN screening s ON s.client_id = c.client_id WHERE c.household_id = ?
        """
        db = sqlite3.connect(self.path)
        self.addCleanup(db.close)
        db.execute("PRAGMA foreign_keys = ON")
        with self.assertRaisesRegex(sqlite3.IntegrityError, "Block full"):
            db.execute(insert, (self.first, "HH-NINE"))
        with self.assertRaisesRegex(sqlite3.IntegrityError, "UNIQUE"):
            db.execute(insert, (self.other, "HH-EIGHT"))
        self.assertEqual(self.scalar("SELECT COUNT(*) FROM appointment"), 8)

    def test_demo_reset_is_separate_and_repeatable(self):
        demo = self.path.with_name("demo.sqlite3")
        seed_demo(demo)
        with self.assertRaises(FileExistsError):
            seed_demo(demo)
        self.assertEqual(self.book(self.eligible("HH-REGULAR"), self.first)[0], 200)
        seed_demo(demo, reset=True)
        db = sqlite3.connect(demo)
        self.addCleanup(db.close)
        self.assertEqual(db.execute("SELECT COUNT(*) FROM appointment").fetchone()[0], 7)
        self.assertEqual(db.execute("SELECT remaining FROM block_schedule ORDER BY start_time LIMIT 1").fetchone()[0], 1)
        self.assertEqual(self.scalar("SELECT COUNT(*) FROM appointment"), 8)

    def test_every_service_date_and_one_hour_block(self):
        actual = {}
        for block in self.blocks:
            start = datetime.fromisoformat(block["start_time"])
            end = datetime.fromisoformat(block["end_time"])
            self.assertEqual(end - start, timedelta(hours=1))
            self.assertEqual(block["capacity"], 8)
            actual.setdefault((start.date(), block["site"]), []).append(start.hour)
        expected = {}
        for offset in range(73):
            day = date(2027, 2, 1) + timedelta(days=offset)
            if day.weekday() in (0, 1):
                expected[day, "Hartwick campus"] = [18, 19]
            if day.weekday() == 5:
                expected[day, "Local library"] = [10, 11, 13, 14]
            if day.weekday() == 4:
                site = "Norwich" if day.month == 2 else "Binghamton"
                if day == date(2027, 4, 2):
                    site = "Utica"
                expected[day, site] = [10, 11, 13, 14]
        self.assertEqual(actual, expected)
        self.assertIn("Apr 02, 2027", self.browser.visit("/staff?site=Utica")[1])


if __name__ == "__main__":
    unittest.main()
