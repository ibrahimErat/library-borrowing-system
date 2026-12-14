# Sprint 2 — Membership and lending

**Scrum Master:** Yiğidhan Soytürk
**Product Owner:** İbrahim Erat
**Record status:** Closed on 14 December 2026

## Sprint goal

A student can be registered as a member, borrow a book, and return it, with BR01–BR06 enforced and tested.

## Work and evidence

| Work | Owner | Evidence |
|---|---|---|
| US-05 Register a member | Abubakr | [PR #37](https://github.com/ibrahimErat/library-borrowing-system/pull/37) and [approval](https://github.com/ibrahimErat/library-borrowing-system/pull/37#pullrequestreview-6235954065) |
| Copy availability operations | Dinkinesh | [PR #38](https://github.com/ibrahimErat/library-borrowing-system/pull/38) |
| US-06 Borrow a book | İbrahim | [PR #41](https://github.com/ibrahimErat/library-borrowing-system/pull/41), reviewed by Dinkinesh |
| US-07 Return a book | Mert | [PR #34](https://github.com/ibrahimErat/library-borrowing-system/pull/34), reviewed by Yiğidhan and İbrahim |
| QS-01 and ADR-002 | Yiğidhan | [PR #40](https://github.com/ibrahimErat/library-borrowing-system/pull/40) (backup review by İbrahim) and [ADR-002](../architecture.md#adr-002-preserve-available-copy-counts-sprint-2) |

| Context map (Catalog, Members, Lending) | İbrahim, completing Dinkinesh's sketch | [architecture.md](../architecture.md#context-map-catalog-members-and-lending) |
| Contribution check (Lab 10) | İbrahim (PO) | [sprint-2-contributions.md](sprint-2-contributions.md), [PR #42](https://github.com/ibrahimErat/library-borrowing-system/pull/42) |

**Result:** the sprint goal is met. US-05, US-06 and US-07 are merged and their issues are closed. 124 tests pass on `main` and [CI is green](https://github.com/ibrahimErat/library-borrowing-system/actions/runs/49282594415).

## Integrated demo (14 December)

Run against a freshly seeded database through the real routes, after #40, #41 and #34 were merged. The book "1984" was set to one copy.

| Step | Result | Copies left / loans |
|---|---|---|
| Jane borrows the last copy | "Jane Doe borrowed '1984'. Due date: 2026-12-28." (BR03: +14 days) | 0 / 1 |
| Another member borrows the same book | "No copies available." (BR01), no loan created | 0 / 1 |
| Jane returns the book | "Book returned." (BR06) | 1 / 1 |
| The same loan is returned again | "This book has already been returned." | 1 / 1 |
| A member with three active loans borrows a fourth book | "A member can have at most three active loans." (BR02) | unchanged |

This matches QS-01: a rejected operation changed zero rows, and the stock stayed between 0 and the total.

## Integration notes

- #41 and #34 both created `app/lending.py`. İbrahim combined `borrow_book` and `return_book` in one module when merging.
- After ADR-002 (#40), the copy change and the loan write are in one `with db:` block for both borrowing and returning. A test forces the loan write to fail and checks that the copy is rolled back too.

## Backlog changes

- A **Return** button in the UI is not part of US-07's acceptance criteria and was not built. It is added to US-10 (borrowing history) for Sprint 3, so a librarian can return a book from the member's loan list.
- The Lending side of the context sketch was not delivered during the sprint. İbrahim added the context map (Catalog, Members, Lending) to `architecture.md` when closing the sprint, because it is part of the Sprint 2 evidence.

## Sprint review and retrospective

Member registration (#37) and copy management (#38) merged on 9 December. Stock integrity (#40), borrowing (#41) and returns (#34) merged on 14 December, after the integrated demo above passed.

**Sprint 1 improvement:** We missed the 48-hour review target. The first reviews of #34 and #38 took under 13 hours, but #37 took about 82 hours, #41 about 4 days, and #40 waited 8 days until a backup reviewer approved it on 14 December. The two-day draft target needs actual story start dates to assess.

**Proposed action:** The Scrum Master checks pending reviews daily and asks for a backup reviewer after 24 hours. At the next review, compare each PR opening time with its first review. **Agreed action for Sprint 3:** If a PR has no review 24 hours after it is opened, the Scrum Master (Dinkinesh in Sprint 3) names a backup reviewer in the team chat. Measure: every Sprint 3 PR gets its first review within 48 hours, checked at the Sprint 3 review.

These notes were collected by İbrahim (PO) and Yiğidhan (SM) and shared with the team in the group chat on 14 December.

**Note on this record:** the closing update ([PR #43](https://github.com/ibrahimErat/library-borrowing-system/pull/43)) was merged by İbrahim without a second review, so that Checkpoint 03 could be submitted on 14 December, one day after its due date. It changes documentation only. The team was asked to read it and report any disagreement in the group chat; corrections go in a follow-up PR.
