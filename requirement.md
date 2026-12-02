# VITA Reservation System Requirements

## Functional Requirements

FR-01: The system shall ask screening questions before booking.
FR-02: The system shall only allow clients who pass screening to book.
FR-03: The system shall show available dates, times, and locations.

| id | what else the system needs to do |
| --- | --- |
| FR-04 | collect the client's full name, phone number and zip code for a reservation. |
| FR-05 | let a scheduling partner enter a booking for a client using the same process. |
| FR-06 | check the remaining space before recording an appointment. |
| FR-07 | check whether the household already has an appointment anywhere in the program. |
| FR-08 | use a common schedule for bookings made through the different channels. |

## how to check the functional requirements

the status column describes the current diagrams. the running starter only demonstrates that fastapi responds.

| id | acceptance check | source and reason | status |
| --- | --- | --- | --- |
| FR-01 | a client starting a booking receives the site screening questions. | ordinary reservation process, step 1. staff need a screening result. | represented in design |
| FR-02 | a client with a failed or missing result cannot select an appointment. a passing result allows selection. | ordinary reservation process, step 2. screening comes before selection. | represented in design |
| FR-03 | a client who passed can see the site, date and time of an available block. a full block cannot be selected. | ordinary reservation process, step 3. the client needs to know where and when to arrive. | represented in design |
| FR-04 | a reservation cannot be completed if any required contact field is missing. | screening and client information. staff need the required contact details. | represented in design |
| FR-05 | a library partner assisting a client follows the same screening, household and capacity rules as the hartwick phone line. | ordinary reservation process, partner paragraph. the booking channel must not change the rules. | represented in design |
| FR-06 | seven appointments in a block leave room for an eighth. a ninth reservation is refused and the count stays at eight. | service locations and recurring schedules. each block has eight spots. | represented in design |
| FR-07 | once a household is identified, a second booking for that household at another site is refused. the original appointment stays recorded. | household appointment rule. the limit applies across the program. the matching procedure is open. | represented in design |
| FR-08 | after a partner takes the last spot, another channel sees that the block is full. | problem statement and ordinary reservation process. all channels need the same availability. | represented in design |

## business rules

| id | rule and check | source | status |
| --- | --- | --- | --- |
| BR-01 | each household may make one appointment across the program. check two different sites as described in FR-07. | household appointment rule | represented in design |
| BR-02 | each appointment lasts one hour. each block holds eight appointments. check the eighth and ninth attempts as described in FR-06. | service locations and recurring schedules | represented in design |
| BR-03 | offer blocks only on the service days and at the times below. for example, a saturday library event has four blocks and leaves noon free. | service locations and recurring schedules | future work |

| location | service days | block start times | daily capacity |
| --- | --- | --- | --- |
| hartwick campus | mondays and tuesdays | 6 p.m., 7 p.m. | 16 |
| local library | saturdays | 10 a.m., 11 a.m., 1 p.m., 2 p.m. | 32 per event |
| norwich | fridays in february | same four daytime starts | 32 |
| utica | first friday in april | same four daytime starts | 32 |
| binghamton | other operating-season fridays before april 15, excluding norwich and utica dates | same four daytime starts | 32 |

## nonfunctional requirements

| id | requirement and acceptance check | source and reason | status |
| --- | --- | --- | --- |
| NFR-01 | protect client privacy. review each proposed extra client field with the manager and record its agreed purpose before collecting it. | screening and client information. the brief requires an agreed purpose for additional information. | future work |
| NFR-02 | keep booking details clear. when shown an available appointment, a client or partner can identify its site, date and time from that choice. | ordinary reservation process, step 3. a client needs all three details to choose correctly. | future work |

## questions for the meeting

- which individual requirement was assigned, and what result would demonstrate it?
- what screening questions does the site ask, how is income defined and what counts as passing?
- what does one household appointment cover? how does a partner recognize a household that booked through another channel? name, phone and zip alone do not establish that.
- who can confirm, correct or cancel a reservation? how do cancellations and follow-ups affect the household rule?

the requirements above use the course VITA project brief. the program-wide household rule is confirmed. its matching procedure and the individual extension are still open.
