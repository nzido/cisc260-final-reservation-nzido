clients who pass screening can book a vita appointment. they can also view document drop-off instructions without taking an appointment spot.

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
