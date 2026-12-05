# 12/04/2026
# main.py — Serves the VITA screening, booking, and drop-off pages at the repository root.
# Version: 0.2
# @TwlxsDev
import os
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
from typing import Annotated

from fastapi import Cookie, Depends, FastAPI, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from reservations import BookingConflict, ClientDetails, FlowStopped, ReservationStore
from season import SITES

ROOT = Path(__file__).resolve().parent
store = ReservationStore(os.environ.get("VITA_DB", ROOT / "data" / "reservations.sqlite3"))
templates = Jinja2Templates(directory=str(ROOT / "templates"))
CHANNELS = {"client": "Client", "partner": "Scheduling partner", "staff": "Staff (phone line)"}
DROP_OFF = {
    "hartwick": ("Hartwick campus", "Bring your documents to GOL 221, Monday and Tuesday 2–4 p.m. and Thursday 10 a.m.–4 p.m."),
    "mobile": ("Mobile partner", "Call 607-555-0142 ahead of time."),
}


@asynccontextmanager
async def lifespan(app):
    store.initialize()
    yield


app = FastAPI(title="VITA appointment reservation system", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(ROOT / "static")), name="static")


def page(request, template, status=200, **context):
    return templates.TemplateResponse(request=request, name=template + ".html", context=context,
                                      status_code=status, headers={"Cache-Control": "no-store"})


def redirect(path):
    return RedirectResponse(path, status_code=303)


def format_date(value):
    return datetime.fromisoformat(value).strftime("%a, %b %d, %Y")


def format_time(value):
    return datetime.fromisoformat(value).strftime("%I:%M %p").lstrip("0")


templates.env.filters.update(day=format_date, clock=format_time)
Token = Annotated[str | None, Cookie(alias="vita_flow")]


def require_details(vita_flow: Token = None):
    screening = store.screening(vita_flow)
    if screening is None or screening["client_id"] is None:
        raise FlowStopped("Pass screening and enter your client details first.")
    return vita_flow


Ready = Annotated[str, Depends(require_details)]
FormText = Annotated[str, Form()]


@app.exception_handler(FlowStopped)
async def stopped(request: Request, error: FlowStopped):
    return page(request, "stopped", status=403, message=str(error))


@app.get("/")
def home(request: Request, channel: str = "client"):
    return page(request, "screening", channels=CHANNELS, channel=channel)


@app.post("/screening")
def screen_client(request: Request, scenario: FormText = "", eligible: FormText = "", channel: FormText = "client"):
    if channel not in CHANNELS or (scenario, eligible) != ("yes", "yes"):
        message = "Complete both screening questions before continuing."
        if "no" in (scenario, eligible):
            message = "Screening did not pass. This demo cannot continue with this case."
        response = page(request, "stopped", status=403, message=message)
        response.delete_cookie("vita_flow")
        return response
    response = redirect("/details")
    response.set_cookie("vita_flow", store.start_screening(channel), httponly=True, samesite="lax")
    return response


@app.get("/details")
def details_form(request: Request, vita_flow: Token = None):
    screening = store.screening(vita_flow)
    if screening is None:
        raise FlowStopped("Pass the simulated screening first.")
    if screening["client_id"] is not None:
        return redirect("/choices")
    return page(request, "details", values={})


@app.post("/details")
def submit_details(request: Request, vita_flow: Token = None, full_name: FormText = "", phone: FormText = "",
                   zip_code: FormText = "", household_id: FormText = ""):
    if store.screening(vita_flow) is None:
        raise FlowStopped("Pass the simulated screening first.")
    details = ClientDetails(full_name.strip(), phone.strip(), zip_code.strip(), household_id.strip().upper())
    try:
        store.save_details(vita_flow, details)
    except ValueError as error:
        return page(request, "details", status=422, error=str(error), values=details)
    return redirect("/choices")


@app.get("/choices")
def choices(request: Request, token: Ready):
    return page(request, "choices")


@app.get("/slots")
def slots():
    return [dict(block) for block in store.schedule()]


def schedule_page(request, site, staff=False, error=None):
    selected = site if site in SITES else "Hartwick campus"
    return page(request, "schedule", status=409 if error else 200, staff=staff, sites=SITES,
                site=selected, blocks=store.schedule(selected), error=error)


@app.get("/booking")
def booking(request: Request, token: Ready, site: str = "Hartwick campus"):
    return schedule_page(request, site)


@app.get("/staff")
def staff_schedule(request: Request, site: str = "Hartwick campus"):
    return schedule_page(request, site, staff=True)


@app.post("/booking")
def submit_booking(request: Request, token: Ready, slot_id: Annotated[int, Form()], site: FormText = ""):
    try:
        store.book_appointment(token, slot_id)
    except BookingConflict as error:
        return schedule_page(request, site, error=str(error))
    return redirect("/confirmation")


@app.get("/confirmation")
def confirmation(request: Request, token: Ready):
    block = store.confirmation(token)
    if block is None:
        return redirect("/choices")
    return page(request, "confirmation", block=block)


@app.get("/drop-off")
def drop_off(request: Request, token: Ready, location: str = ""):
    if location and location not in DROP_OFF:
        return page(request, "drop_off", locations=DROP_OFF, status=404, error="Choose a listed location.")
    return page(request, "drop_off", locations=DROP_OFF, selected=DROP_OFF.get(location))
