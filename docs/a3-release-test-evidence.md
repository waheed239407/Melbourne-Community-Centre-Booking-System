# A3 release acceptance evidence

## Tested revision

Revision: [66fe29c](https://github.com/waheed239407/Melbourne-Community-Centre-Booking-System/commit/66fe29cd6c58af6f014ee47291b4a7896b4c7680), 30 November 2026 UTC.

The [application workflow](https://github.com/waheed239407/Melbourne-Community-Centre-Booking-System/actions/runs/46462843217) completed successfully on the release candidate.

| Check | Actual result | Evidence |
|---|---|---|
| Backend unit tests | 30 passed, 0 failed | [Unit log](https://github.com/waheed239407/Melbourne-Community-Centre-Booking-System/actions/runs/46462843217/job/142003439804) |
| PostgreSQL API smoke tests | 29 passed, 0 failed | [Integration log](https://github.com/waheed239407/Melbourne-Community-Centre-Booking-System/actions/runs/46462843217/job/142003439769) |
| Account verification integration | 6 passed, 0 failed | Same integration log |
| Fresh PostgreSQL schema and seed | Passed in isolated CI database | Same integration log |
| React production build | Passed | [Build log](https://github.com/waheed239407/Melbourne-Community-Centre-Booking-System/actions/runs/46462843217/job/142003439164) |
| Backend dependency audit | 0 vulnerabilities reported | Unit log |
| Chromium regression | 5 passed, 0 failed. [Completed workflow](https://github.com/waheed239407/Melbourne-Community-Centre-Booking-System/actions/runs/46462843389) | Browser workflow |

Fresh browser screenshots: [GitHub Actions artifact](https://github.com/waheed239407/Melbourne-Community-Centre-Booking-System/actions/runs/46462843389/artifacts/15399142409).

## Extended release checks

The [application workflow on revision 193c4ff](https://github.com/waheed239407/Melbourne-Community-Centre-Booking-System/actions/runs/46466378127) passed the unit, database and frontend jobs again. The isolated room-search benchmark returned 100 successful responses from 100 concurrent requests, p95 93 ms, maximum 94 ms, total elapsed 108 ms. This is a read-only burst test, not evidence of 100 active authenticated users or sustained production load.

The [expanded browser workflow](https://github.com/waheed239407/Melbourne-Community-Centre-Booking-System/actions/runs/46466378144) passed eight of nine checks, including the new facility filter, room settings, CSV download and keyboard navigation tests. The room closure test timed out while locating the room selector by its exact accessible name. Revision [d8e0896](https://github.com/waheed239407/Melbourne-Community-Centre-Booking-System/commit/d8e0896976848a5f9a07cd61e07a21c061d6f2b7) adds the explicit accessible name. The corrected workflow requires confirmation. [Screenshot artifact from the expanded run](https://github.com/waheed239407/Melbourne-Community-Centre-Booking-System/actions/runs/46466378144/artifacts/15400627959) contains the successful control screenshots.

## Requirement acceptance

| Requirement | Implementation and observed result |
|---|---|
| FR-01 Accounts | Existing account flow, six verification checks passed |
| FR-02 to FR-04 Search and availability | Facility catalogue and filter added, positive and invalid filter tests passed |
| FR-05 to FR-07 Booking and cancellation | Request, retrieval and cancellation smoke checks passed |
| FR-08 to FR-09 Staff decisions | Staff list access, approval, rejection and overlap prevention passed |
| FR-10 Room administration | Staff-only catalogue and settings, inactive-room exclusion and capacity changes passed. Flexible closure times are implemented. The browser locator issue was corrected and the end-to-end closure rerun remains to be confirmed |
| FR-11 Notifications | Queued SMTP worker implemented, test transport success and failure tests passed. Real provider delivery remains unverified |
| FR-12 Reporting | Staff-only CSV tested with rejected booking and contact-data exclusion. Confirm exact client report fields and format |
| Community events | Submission, personal list, staff moderation and approved public listing passed |

The SMTP worker is opt-in. It excludes classroom demo addresses and records delivery outcomes. The simulated transport tests do not establish real mailbox delivery.

## Project management and release status

| State | Work |
|---|---|
| Completed | Source changes and test implementation, fresh database CI, unit tests, frontend build and Chromium regression |
| In verification | Room closure rerun, Windows installation and final manual walkthrough |
| Outstanding | Real SMTP, complete client acceptance, full accessibility and sustained mixed-workload performance verification, Windows clean install, independent review, confirmed meeting records and RACI |

Project collaboration: [PR #14](https://github.com/waheed239407/Melbourne-Community-Centre-Booking-System/pull/14), [release issue #15](https://github.com/waheed239407/Melbourne-Community-Centre-Booking-System/issues/15), [commit history](https://github.com/waheed239407/Melbourne-Community-Centre-Booking-System/commits/feature/a3-final-readiness/). The earlier [Task 3 issue register](https://github.com/waheed239407/Melbourne-Community-Centre-Booking-System/issues) and [board baseline](https://github.com/waheed239407/Melbourne-Community-Centre-Booking-System/commit/078c6ecd1090304891267f1488a36fc462de3741) remain available. This is a current status record, not a claim of historical board activity.

## Manual walkthrough of new controls

1. Open Find a space, select Kitchen and search. The seeded Banksia Room should match. Clear the facility filter to restore all otherwise eligible rooms.
2. Sign in as the seeded staff account. Open Room administration, change the capacity of an unused room, save, verify public search and restore the original capacity.
3. Change an unused room to Inactive, verify that it disappears from public search, then restore Active. An approved future booking must prevent deactivation.
4. Use Block room time, select a room, a future date and a start/end time. Verify the slot is excluded from availability.
5. Under Booking report, choose a status and select Export booking CSV. Open the file and confirm the expected booking and absence of resident contact information.
6. Configure an authorised SMTP provider and enable booking delivery. Use a verified test account with a controlled inbox. Confirm the message and the corresponding delivery status. Do not use seed demo addresses for this check.

Capture dated screenshots of the actual results. The final report and ZIP must refer to the same tested source revision.
