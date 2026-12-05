# 12/04/2026
# season.py — Generates the fictional 2027 VITA service calendar at the repository root.
# Version: 0.1
# @TwlxsDev
from datetime import date, datetime, time, timedelta

SEASON_START = date(2027, 2, 1)
SEASON_END = date(2027, 4, 14)
SITES = {
    "Hartwick campus": "Mondays and Tuesdays",
    "Local library": "Saturdays",
    "Norwich": "Fridays in February",
    "Utica": "First Friday in April",
    "Binghamton": "Other Fridays before April 15",
}


def site_for_day(day):
    if day.weekday() in (0, 1):
        return "Hartwick campus"
    if day.weekday() == 5:
        return "Local library"
    if day.weekday() == 4:
        if day.month == 2:
            return "Norwich"
        if day.month == 4 and day.day <= 7:
            return "Utica"
        return "Binghamton"
    return None


def season_blocks():
    day = SEASON_START
    while day <= SEASON_END:
        site = site_for_day(day)
        if site:
            hours = (18, 19) if site == "Hartwick campus" else (10, 11, 13, 14)
            for hour in hours:
                start = datetime.combine(day, time(hour))
                end = start + timedelta(hours=1)
                yield site, start.isoformat(timespec="minutes"), end.isoformat(timespec="minutes")
        day += timedelta(days=1)
