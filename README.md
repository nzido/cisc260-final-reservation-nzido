# VITA appointment reservation system

CISC260 individual final project. hartwick and its scheduling partners need one way to screen clients, find an open appointment and record the booking.

## current progress

the use case diagram shows who uses the system. the erd shows how a location, a time block and an appointment fit together. the fastapi starter runs locally and responds to `GET /`. booking, screening and sqlite storage are still pending.

- [use case diagram](Design%20Diagrams/VITA-use-cases.png)
- [database diagram](Design%20Diagrams/VITA-ERD.png)
- [requirements and open questions](requirement.md)

## run on a mac

open this project folder in vs code. run these commands from the folder that contains `main.py`.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

open http://127.0.0.1:8000/docs. select `GET /`, then **try it out** and **execute**. the expected status is `200` and the response is `{"message":"Hello World"}`. this request reads no client data and saves nothing. the api description is at http://127.0.0.1:8000/openapi.json.

to test from a second terminal while the server is running:

```sh
curl -i http://127.0.0.1:8000/
```

press control+c in the server terminal to stop it. on later runs, activate the existing environment and start uvicorn again.

## first booking feature to build

start with FR-03. after a client passes screening, what should they see when they look for an appointment? use one fictional example: hartwick campus, monday, february 1, 2027, 6 to 7 p.m. show how the location and time block in the erd provide the details. with seven bookings the block still has one spot. with eight bookings the block is full.

## source of the starter

`main.py` reuses the hello world example from the earlier class setup exercise. [class setup file](https://github.com/nzido/CISC260-STEM-Book-Management-System/blob/main/fastapi-setup/main.py) · [assigned vs code tutorial](https://code.visualstudio.com/docs/python/tutorial-fastapi)
