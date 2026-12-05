# VITA reservation requirements

## Implemented prototype

The local FastAPI app starts with simulated screening, collects fictional client details, and offers in-person booking or document drop-off. HTML booking and staff pages and the JSON schedule at `GET /slots` read the same SQLite database. Bookings persist after restart. Source references below refer to sections of the course VITA project brief.

| ID | Working behavior and acceptance check | Course source |
|---|---|---|
| FR-01 | Start with simulated screening. Both questions require a Yes. Missing or failed answers stop progression. | Ordinary reservation process, step 1 |
| FR-02 | Require a recorded screening pass and completed client details at the service choice, booking, and drop-off routes. A direct booking submission without them is refused. | Ordinary reservation process, step 2 |
| FR-03 | Show site, date, and one-hour blocks with their open counts. A full block has no booking button. A stale submission returns refreshed availability. | Ordinary reservation process, step 3 |
| FR-04 | Require full name, phone number, and five-digit ZIP code. Missing details keep the form open. | Screening and client information |
| FR-05 | Scheduling partners and phone-line staff can screen and book on behalf of clients through the same route and transaction as clients. | Ordinary reservation process, partner paragraph |
| FR-06 | Check capacity at save time. The eighth household can book, and a ninth household receives a full-block message. | Service locations and recurring schedules |
| FR-07 | Reject a second appointment for the same fictional household ID anywhere in the program, preserving the first appointment. | Household appointment rule |
| FR-08 | A partner taking the last spot changes availability for clients and staff at the next page load. A stale choice is checked again when submitted. | Problem statement and ordinary reservation process |

## Extension FR01 — Offer document drop-off

After screening and details, show **Book an in-person appointment** and **Drop off my documents**. A client choosing drop-off selects a location.

- **Hartwick campus.** GOL 221, Monday and Tuesday 2–4 p.m. and Thursday 10 a.m.–4 p.m.
- **Mobile partner.** “Call 607-555-0142 ahead of time.” This number is fictional.
- Both display “VITA staff will prepare your return and call you when it is ready for pickup.” Opening either page uses zero appointment spots. The live tests compare the total appointment count and every block's availability before and after viewing each page.

## Class rules and service times

- **BR-01.** One appointment per household across all sites. A unique household ID on each appointment enforces the rule in SQLite.
- **BR-02.** Each block lasts one hour and holds eight appointments. The save transaction checks capacity under a write lock. A SQLite insert trigger also enforces the limit.
- **BR-03.** The demo generates only the blocks below, in Eastern time. Each daytime event has four blocks and no noon start.

| Site | Days | One-hour block start times |
|---|---|---|
| Hartwick campus | Mondays and Tuesdays | 6 p.m., 7 p.m. (16 places per day) |
| Local library | Saturdays | 10 a.m., 11 a.m., 1 p.m., 2 p.m. (32 places) |
| Norwich | Fridays in February | Same four daytime blocks |
| Utica | First Friday in April | Same four daytime blocks |
| Binghamton | Other operating-season Fridays before April 15, excluding Norwich and Utica | Same four daytime blocks |

## Other requirements and limits

- **NFR-01, client privacy.** The demo asks for the three required contact fields and a fictional household ID for the one-household rule. Staff and JSON schedules expose counts and times. Generated databases stay local and are ignored by Git. Manager agreement on any extra real-client fields remains outstanding. Source: screening and client information.
- **NFR-02, readable booking details.** Clients and partners see the selected site, date, and time on confirmation. Source: ordinary reservation process, step 3.
- **Screening.** The course questionnaire was absent from the repo. The clearly labeled simulated questions ask whether the case is fictional and whether its scenario specifies a pass. They cannot establish real VITA eligibility.
- **Households.** The real matching method is undecided. For demonstrations, one fictional ID beginning with `HH-` identifies a household across sites and channels. Case is normalized. ZIP is contact information and may be shared by unrelated households.
- **Season.** February 1 through April 14, 2027 is the chosen demo range based on the original February 2027 example and April cutoff. A definitive season start was not supplied.
- **Roles and pickup.** Channel selection and the aggregate staff page are for a local fictional demo. Staff authentication, tax preparation, and pickup calls are outside this prototype.
