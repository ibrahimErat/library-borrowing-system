# Sprint 2 — Contribution check (Lab 10)

**Prepared by:** İbrahim Erat (Product Owner, Sprint 2)
**Data as of:** 14 December 2026, taken from GitHub (pull requests, reviews, issues)
**Scope:** Sprint 0 to Sprint 2, so the balance across the whole project is visible.

## Work per member

| Member | Stories and tasks | Pull requests (authored) | Reviews given |
|---|---|---|---|
| İbrahim Erat | TS-01–TS-05 (repo, CI, database foundation), US-06 Borrow a book, completed US-02 tests, Sprint 1 record, board and backlog issues | [#7](https://github.com/ibrahimErat/library-borrowing-system/pull/7), [#26](https://github.com/ibrahimErat/library-borrowing-system/pull/26), [#28](https://github.com/ibrahimErat/library-borrowing-system/pull/28), [#36](https://github.com/ibrahimErat/library-borrowing-system/pull/36) merged; [#41](https://github.com/ibrahimErat/library-borrowing-system/pull/41) open | 6: #10, #30, #33, #34, #35, #39 |
| Abubakr Gafarov | Backlog, US-04 Delete a book, US-05 Register a member | [#12](https://github.com/ibrahimErat/library-borrowing-system/pull/12), [#35](https://github.com/ibrahimErat/library-borrowing-system/pull/35), [#37](https://github.com/ibrahimErat/library-borrowing-system/pull/37) merged; #11, #29, #31, #32 merged without feature code (see below) | 1: #38 |
| Mert Gumus | Team agreement and DoD, US-01 Add a book, US-07 Return a book, report section H | [#8](https://github.com/ibrahimErat/library-borrowing-system/pull/8), [#33](https://github.com/ibrahimErat/library-borrowing-system/pull/33), [#39](https://github.com/ibrahimErat/library-borrowing-system/pull/39) merged; [#34](https://github.com/ibrahimErat/library-borrowing-system/pull/34) open | 3: #7, #12, #26 |
| Dinkinesh Nure | Sprint 0 report, US-02 List books (started), copy availability operations and context sketch | [#9](https://github.com/ibrahimErat/library-borrowing-system/pull/9), [#38](https://github.com/ibrahimErat/library-borrowing-system/pull/38) merged; [#14](https://github.com/ibrahimErat/library-borrowing-system/pull/14) open (superseded) | 1: #8 |
| Yiğidhan Soytürk | Glossary, risks and architecture, US-03 Edit a book, QS-01 and ADR-002, Sprint 2 record | [#10](https://github.com/ibrahimErat/library-borrowing-system/pull/10), [#30](https://github.com/ibrahimErat/library-borrowing-system/pull/30) merged; [#40](https://github.com/ibrahimErat/library-borrowing-system/pull/40) open | 4: #9, #34, #36, #37 |

Every member has at least one merged feature or document with their own commits.

## Sprint 2 reviews

| PR | Author | Assigned reviewer | Opened | First review | Status |
|---|---|---|---|---|---|
| #37 Register a member | Abubakr | Yiğidhan | 4 Dec | 8 Dec | Merged 9 Dec |
| #38 Copy availability | Dinkinesh | Abubakr | 5 Dec | 5 Dec | Merged 9 Dec |
| #34 Return a book | Mert | İbrahim | 3 Dec | 4 Dec (Yiğidhan), 13 Dec (İbrahim, after the update on 12 Dec) | Approved |
| #40 Stock integrity, ADR-002 | Yiğidhan | Mert | 6 Dec | — | Waiting for review |
| #41 Borrow a book | İbrahim | Dinkinesh | 9 Dec | — | Waiting for review |

## Imbalances found

1. **Reviews are uneven.** İbrahim and Yiğidhan gave 10 of the 15 approvals. Dinkinesh and Abubakr gave one each. Two assigned Sprint 2 reviews (#40 by Mert, #41 by Dinkinesh) are still open, more than 48 hours after the request.
2. **Pull requests without feature code.** #29, #31 and #32 (Abubakr) contained no new feature code and were merged by their author without an approval. #29 also merged #28 into `main` before its review. Abubakr's later PRs (#35, #37) were done correctly: tests first, a clear description and an approved review.
3. **Work taken over.** US-02 was finished by İbrahim in #36 because #14 was not updated for a week. Integration and merge conflict resolution (#30, #33, #35, #40) were also done mostly by İbrahim.
4. **Context sketch incomplete.** The Sprint 2 sketch in `architecture.md` shows the Catalog side only. The Lending side is still missing.

## Actions

| Action | Owner | Check |
|---|---|---|
| Finish the two open Sprint 2 reviews (#40, #41). If there is no review within 24 hours, ask a backup reviewer (retro action). | Yiğidhan (SM) | Both PRs merged before Sprint 3 work starts |
| Each member gives at least two written reviews in Sprint 3. | All, checked by Dinkinesh (Sprint 3 SM) | Count in the Sprint 3 contribution check |
| No PR is merged without an approval from another member. | All | Zero self-merged PRs in Sprint 3 |
| Add the Lending side to the context sketch. | Dinkinesh | Merged before the Sprint 3 review |
