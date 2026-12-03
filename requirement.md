# vita reservation requirements

## works now

- `GET /slots` returns one hardcoded example: hartwick campus, 2027-02-01, 6-7pm.
- it does not check availability, screen clients, save bookings, or use sqlite.
- the individual requirement is unassigned until i confirm it.

## planned features

these features are in the design only. none of the checks below are implemented yet.
sources refer to sections of the course vita project brief.

- FR-01: ask screening questions before booking. check: show the questions when booking starts. source: ordinary reservation process, step 1.
- FR-02: only let clients who pass screening book. check: block selection if the result is missing or failed. source: ordinary reservation process, step 2.
- FR-03: show available sites, dates, and times. check: show open blocks and prevent full blocks from being selected. source: ordinary reservation process, step 3.
- FR-04: collect the client's full name, phone number, and zip code. check: reject a booking if any required field is missing. source: screening and client information.
- FR-05: let a scheduling partner book for a client using the same process. check: apply the same screening, household, and capacity rules as the hartwick phone line. source: ordinary reservation process, partner paragraph.
- FR-06: check space before saving a booking. check: allow an eighth appointment and reject a ninth. source: service locations and recurring schedules.
- FR-07: check for an existing household appointment across all sites. check: reject a second booking at another site and keep the first. source: household appointment rule.
- FR-08: use one shared schedule for all booking channels. check: when a partner takes the last spot, other channels show the block as full. source: problem statement and ordinary reservation process.

the diagrams show screening, booking, client details, capacity, the household limit, and a shared schedule.
the partner's screening and slot-viewing connections still need to be added.
the method for matching households is still undecided.

## class rules

- BR-01: one appointment per household across the program. this rule is confirmed and in the design only. check: reject a second appointment, even at another site. source: household appointment rule.
- BR-02: appointments last one hour. each block holds eight appointments. this is in the design only. check: verify the block length and allow eight bookings, not nine. source: service locations and recurring schedules.
- BR-03: offer blocks only on the service days and times below. this is future work. check: a saturday library event has four blocks and no noon block. source: service locations and recurring schedules.

## service times

source: service locations and recurring schedules.

- hartwick campus: mondays and tuesdays at 6 p.m. and 7 p.m. 16 appointments per day.
- daytime blocks start at 10 a.m., 11 a.m., 1 p.m., and 2 p.m. 32 appointments per day or event.
- local library: saturdays, using the daytime blocks.
- norwich: fridays in february, using the daytime blocks.
- utica: the first friday in april, using the daytime blocks.
- binghamton: other fridays in the operating season before april 15, excluding norwich and utica dates. uses the daytime blocks.

## other requirements

these are future work.

- NFR-01: protect client privacy. check: get the manager's agreement on the purpose of each extra client field before collecting it. source: screening and client information.
- NFR-02: make booking details easy to read. check: a client or partner can identify the site, date, and time of a choice. source: ordinary reservation process, step 3.
