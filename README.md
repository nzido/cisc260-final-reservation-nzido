# CISC 260 · VITA appointment reservations

Nicholas Zido’s local prototype uses server-rendered HTML, FastAPI, and SQLite. A client, scheduling partner, or phone-line staff member starts with the same screening. An eligible client can book an appointment or read document drop-off instructions. Use fictional cases only.

## Mac setup

From the repository root in VS Code’s terminal, use Python 3.14 (tested with 3.14.8). Python includes SQLite. For a new checkout:

```sh
python3 --version
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

### Start the regular schedule

```sh
.venv/bin/python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Open [the screening page](http://127.0.0.1:8000/). The first start creates the calendar in `data/reservations.sqlite3` with zero bookings. Later starts reuse it. Stop the server with Control-C.

### Start or repeat the seven-of-eight demo

Stop any server using port 8000 first. The reset command replaces only the dedicated fictional `data/demo.sqlite3`. Leave off `--reset` to create it only if it does not already exist.

```sh
.venv/bin/python -m demo_data --reset
VITA_DB=data/demo.sqlite3 .venv/bin/python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Hartwick campus on Monday, February 1, 2027, from 6 to 7 p.m. starts with **one open spot**. The seven seeded households are `HH-SEED-1` through `HH-SEED-7`. To demonstrate persistence, stop and relaunch with the same `VITA_DB` command. Run the seed command only when you want to start the demo over.

## What to click

1. Open **Staff schedule** and check the first Hartwick block. It shows **1 of 8** open. Return to **Hartwick VITA**. Choose **Client**, answer **Yes** twice, and select **Check screening**.
2. Enter **Taylor Example**, **607-555-0180**, **13820**, and **HH-MAPLE**. Select **Continue → Drop off my documents → Hartwick campus**. Use **Choose another location → Mobile partner** to show the call-ahead number and shared pickup message.
3. Select **Back to service choices → Book an in-person appointment**. The first Hartwick block still shows **1 of 8**. Leave that page open to demonstrate a stale choice.
4. In a **separate browser or private window**, start at the screening page as **Scheduling partner**. Use **Yes** twice, **Casey Example**, **607-555-0181**, **13820**, and **HH-CEDAR**. Choose in-person booking and click **Book** on the first Hartwick block. The confirmation shows site, date, and time.
5. In the first window click **Book** on the previously open block. The app explains that it filled and displays the current times. Select another time to book **HH-MAPLE**. Staff now see **0 of 8** open on the first block.
6. Start another screening with **HH-CEDAR**, choose **Local library → Show times**, and select any open block. The household-limit message explains why the original Hartwick appointment is kept. For the screening stop, start again and answer **No** to either question.

## Run the tests

```sh
.venv/bin/python -m unittest discover -s tests -v
```

Tests start real Uvicorn servers on temporary loopback ports, submit HTML forms with separate cookie jars, and inspect isolated, seeded SQLite files. They cover screening, missing details, the entire service calendar, shared availability, booking confirmation after a server restart, both refusal rules, simultaneous booking attempts, and both drop-off choices. They can run while your own demo is open.

## Follow a booking in the code

| Step | Entry point and behavior |
|---|---|
| Screen and collect details | `main.screen_client` records a pass and sets an opaque browser cookie. `main.submit_details` and `ClientDetails.validate` collect the required fields. `main.require_details` guards both service choices. |
| View shared availability | `main.schedule_page` calls `ReservationStore.schedule` for both booking and staff pages. The SQLite view `block_schedule` counts saved appointments. `GET /slots` exposes the same schedule as JSON. |
| Save the booking | `main.submit_booking` calls `ReservationStore.book_appointment` in `reservations.py`. It takes a SQLite write lock with `BEGIN IMMEDIATE`, checks for an existing household booking, reads remaining capacity, and inserts in the same transaction. Returning commits the transaction. An exception rolls it back. |
| Enforce database limits | `schema.sql` defines the unique household constraint and the `block_capacity` insert trigger. All channels use this database. |
| Confirm | `main.confirmation` reads the saved booking for the current screening and displays its site, date, and local time. |
| Read drop-off instructions | `main.drop_off` selects an entry from `DROP_OFF` and renders `templates/drop_off.html`. The route reads the screening to verify eligibility and makes zero appointment writes. |

## Assumptions and report materials

The official screening questions and a real household-matching method were not supplied. Both questions are simulated. Clients sharing a demo household reuse the same fictional ID. Different households may share a ZIP code. The fixed demo season runs February 1 through April 14, 2027, in Eastern time. Channel selection simulates the three roles. The staff schedule shows aggregate counts. Pickup calls and physical document handling happen outside the prototype.

[Requirements and course rule mapping](requirement.md) · [Editable report diagrams and PNG previews](Design%20Diagrams/)
