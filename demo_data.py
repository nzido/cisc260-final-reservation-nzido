# 12/04/2026
# demo_data.py — Seeds the separate fictional SQLite demo at the repository root.
# Version: 0.1
# @TwlxsDev
import argparse
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from reservations import ClientDetails, ReservationStore

DEMO_PATH = Path(__file__).resolve().parent / "data" / "demo.sqlite3"


def populate_demo(store):
    store.initialize()
    first = store.schedule("Hartwick campus")[0]
    for number in range(1, 8):
        token = store.start_screening("client")
        details = ClientDetails(f"Demo Client {number}", f"607-555-010{number}", "13820", f"HH-SEED-{number}")
        store.save_details(token, details)
        store.book_appointment(token, first["slot_id"])


def seed_demo(path, reset=False):
    """Publish the complete seed in one step, preserving existing data on failure."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as folder:
        staged = Path(folder) / "seed.sqlite3"
        populate_demo(ReservationStore(staged))
        if reset:
            staged.replace(path)
        else:
            os.link(staged, path)  # Fails if another process already created this file.


def main():
    parser = argparse.ArgumentParser(description="Prepare the dedicated seven-of-eight demo database.")
    parser.add_argument("--reset", action="store_true", help="Replace data/demo.sqlite3. Stop its server first.")
    args = parser.parse_args()
    try:
        seed_demo(DEMO_PATH, reset=args.reset)
    except FileExistsError:
        parser.exit(1, "Demo already exists. Stop its server and use --reset to start again.\n")
    print(f"{DEMO_PATH}: Hartwick campus, Feb 1, 2027, 6–7 p.m. has 7 of 8 appointments.")


if __name__ == "__main__":
    main()
