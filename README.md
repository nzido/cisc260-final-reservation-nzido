# Individual requirement FR01 — Offer document drop-off

After screening and entering their details, clients can choose “Drop off my documents.”

- Hartwick campus accepts documents in GOL 221 on Monday and Tuesday from 2–4 p.m. and Thursday from 10 a.m.–4 p.m.
- For a mobile site, the client sees the partner’s phone number and a reminder to call ahead.
- VITA staff prepare the return and call when it is ready for pickup. Viewing drop-off instructions uses zero appointment spots.

Nicholas Zido | [GitHub repository](https://github.com/nzido/cisc260-final-reservation-nzido)

screening is simulated. use made-up client details and give everyone in the same household the same fictional id, like `hh-maple`.

on a mac with python 3.14, open a terminal in the project folder and run:

```sh
python3 --version
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

start the site. it saves bookings in `data/reservations.sqlite3`.

```sh
.venv/bin/python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

open the [local website](http://127.0.0.1:8000/) or the [swagger api docs](http://127.0.0.1:8000/docs).

to try the demo, stop the server with ctrl+c. these commands reset `data/demo.sqlite3` and start the site with one spot left in the first hartwick block.

```sh
.venv/bin/python -m demo_data --reset
VITA_DB=data/demo.sqlite3 .venv/bin/python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

run the tests from the project folder:

```sh
.venv/bin/python -m unittest discover -s tests -v
```

[project requirements](requirement.md) · [diagrams](Design%20Diagrams/)
