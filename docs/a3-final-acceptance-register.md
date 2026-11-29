# A3 final showcase and release acceptance

## Installation and handover

The submission archive must contain frontend, backend, database/schema.sql, package manifests, application images, README and supporting documentation. Exclude local credentials, dependencies and generated build folders.

Use a fresh PostgreSQL database and follow the README. Vite listens on 127.0.0.1:5173 and the API listens on port 3001. The backend environment template uses the matching frontend origin.

## Acceptance register

| ID | Requirement | Acceptance criterion | Existing evidence | Final status |
|---|---|---|---|---|
| QA01 | Account access | Register, verify and sign in | E07, E08 and verification integration checks | Final regression required |
| QA02 | Room search | Search by date, time and capacity | E02 | Final regression required |
| QA03 | Facility filtering | Filter by required facilities | Partial at Task 3 | Outstanding verification |
| QA04 | Availability | Approved bookings and blocks affect search results | E14 | Final regression required |
| QA05 | Booking request | Valid request persists as Pending | E04 | Final regression required |
| QA06 | Booking history | Resident sees own request and decision | E04, E13 | Final regression required |
| QA07 | Cancellation | Eligible booking changes to Cancelled | E12, E13 | Final regression required |
| QA08 | Staff review | Authorised staff see requests and decision controls | E05 | Final regression required |
| QA09 | Booking decisions | Approval, rejection and conflict prevention | E06 and API checks | Final regression required |
| QA10 | Room administration | Agreed room management and closure controls work | Partial at Task 3 | Outstanding verification |
| QA11 | Notifications | Configured delivery produces the required notification | Local verification and queued records only | Outstanding verification |
| QA12 | Reporting | Required reports and export formats work | Summary counts only at Task 3 | Outstanding verification |
| QA13 | Event moderation | Pending event becomes public after staff approval | E09 to E11 | Final regression required |
| QA14 | Accessibility | Keyboard, zoom and screen-reader checks meet agreed criteria | Responsive browser checks only | Outstanding verification |
| QA15 | Performance | Measure response times against agreed targets | No formal performance result supplied | Outstanding verification |
| QA16 | Load | Test agreed concurrent-user capacity | No formal load result supplied | Outstanding verification |

Existing evidence is dated 25 November 2026. A final pass requires a new observed result, the tested revision and a reproducible evidence reference. Do not use classroom verification codes or private credentials in screenshots.

## Showcase schedule

| Segment | Duration |
|---|---|
| Client requirements and project description | 1 minute |
| Architecture and security boundaries | 1.5 minutes |
| Project management and RACI | 1.5 minutes |
| Account access and database connectivity | 1.5 minutes |
| Room search, booking and staff decision | 4.5 minutes |
| Community events | 1 minute |
| Testing, limitations and handover | 1 minute |
| Questions and answers | 3 minutes |

## Evidence links

- [Active branch](https://github.com/waheed239407/Melbourne-Community-Centre-Booking-System/tree/ui/ux-overhaul)
- [Task 2 architecture baseline](https://github.com/waheed239407/Melbourne-Community-Centre-Booking-System/commit/6b15a585bcd3d482e365811d10bddbc64784a037)
- [Task 2 project management baseline](https://github.com/waheed239407/Melbourne-Community-Centre-Booking-System/commit/078c6ecd1090304891267f1488a36fc462de3741)
- [Issue register](https://github.com/waheed239407/Melbourne-Community-Centre-Booking-System/issues)
- [UI pull request](https://github.com/waheed239407/Melbourne-Community-Centre-Booking-System/pull/13)
- [Application tests](https://github.com/waheed239407/Melbourne-Community-Centre-Booking-System/actions/runs/45587530913)
- [Browser tests](https://github.com/waheed239407/Melbourne-Community-Centre-Booking-System/actions/runs/45587530970)

## Release gate

The group must confirm final client acceptance, successful clean installation, current regression results, genuine meeting records, RACI allocations and individual contributions. Each member completes the TeamMates survey individually. The final report is limited to 1,000 words and includes the user manual, architecture and supporting collaboration evidence.
