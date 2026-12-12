# Sprint 2 — Membership and lending

**Scrum Master:** Yiğidhan Soytürk
**Product Owner:** İbrahim Erat
**Record status:** In progress

## Sprint goal

A student can be registered as a member, borrow a book, and return it, with BR01–BR06 enforced and tested.

## Work and evidence

| Work | Owner | Evidence |
|---|---|---|
| US-05 Register a member | Abubakr | [PR #37](https://github.com/ibrahimErat/library-borrowing-system/pull/37) and [approval](https://github.com/ibrahimErat/library-borrowing-system/pull/37#pullrequestreview-6235954065) |
| Copy availability operations | Dinkinesh | [PR #38](https://github.com/ibrahimErat/library-borrowing-system/pull/38) |
| US-06 Borrow a book | İbrahim | [PR #41](https://github.com/ibrahimErat/library-borrowing-system/pull/41) |
| US-07 Return a book | Mert | [PR #34](https://github.com/ibrahimErat/library-borrowing-system/pull/34) |
| QS-01 and ADR-002 | Yiğidhan | [PR #40](https://github.com/ibrahimErat/library-borrowing-system/pull/40) and [ADR-002](../architecture.md#adr-002-preserve-available-copy-counts-sprint-2) |

## Sprint review and retrospective

Member registration (#37) and copy management (#38) merged on 9 December. Borrowing (#41) and returns (#34) still need an integrated demo. Check that the last copy can be borrowed, a second request fails without creating a loan, and returning twice restores only one copy.

**Sprint 1 improvement:** We missed the 48-hour review target. The first reviews of #34 and #38 took under 13 hours, but #37 took about 82 hours and #40 was still awaiting review after 48 hours. The two-day draft target needs actual story start dates to assess.

**Proposed action:** The Scrum Master checks pending reviews daily and asks for a backup reviewer after 24 hours. At the next review, compare each PR opening time with its first review. Confirm the action and record demo feedback with the team before closing the sprint.
