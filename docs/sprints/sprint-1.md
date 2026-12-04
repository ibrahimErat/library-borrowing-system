# Sprint 1 — Book management

**Planned dates:** 24 – 30 November 2026 (one-week sprint, compressed because the team formed late)
**Actually closed:** 4 December 2026 (see process problem below)
**Scrum Master:** Mert Gumus · **Product Owner:** Abubakr Gafarov
**Repository:** https://github.com/ibrahimErat/library-borrowing-system · **Board:** https://github.com/users/ibrahimErat/projects/1

## Sprint goal

A librarian can add, edit and delete books, and everyone can see the book list with available copies.

**Result:** goal reached. All four stories are merged into `main` and demonstrable with `flask init-db && flask seed && flask run`.

## Selected backlog items and result

| Item | Owner | Pull request | Reviewed by | Result |
|---|---|---|---|---|
| TS-05 Database foundation (#27) | İbrahim Erat | [#28](https://github.com/ibrahimErat/library-borrowing-system/pull/28) | — (merged without review, see below) | Done |
| US-01 Add a book (#15) | Mert Gumus | [#33](https://github.com/ibrahimErat/library-borrowing-system/pull/33) | İbrahim Erat | Done |
| US-02 List books with availability (#16) | Dinkinesh Nure → completed by İbrahim Erat | list page in [#30](https://github.com/ibrahimErat/library-borrowing-system/pull/30); tests and `get_book` in [#PR](https://github.com/ibrahimErat/library-borrowing-system/pull/PR) | Yiğidhan Soytürk | Done |
| US-03 Edit a book (#17) | Yiğidhan Soytürk | [#30](https://github.com/ibrahimErat/library-borrowing-system/pull/30) | İbrahim Erat | Done |
| US-04 Delete a book (#18) | Abubakr Gafarov | [#35](https://github.com/ibrahimErat/library-borrowing-system/pull/35) | İbrahim Erat | Done |

**Not finished in Sprint 1:** Dinkinesh's own PR [#14](https://github.com/ibrahimErat/library-borrowing-system/pull/14) (first version of the list page) was not updated after the database foundation was merged, so the remaining US-02 work was taken over by İbrahim on 4 December.

**Started early (Sprint 2 item):** US-07 Return a book, PR [#34](https://github.com/ibrahimErat/library-borrowing-system/pull/34) by Mert, reviewed by Yiğidhan. It is not counted in Sprint 1.

## Acceptance criteria demonstrated

| Story | Acceptance criterion | Evidence (automated test) |
|---|---|---|
| US-01 | Title and author are required; nothing is saved on error | `test_title_and_author_are_required`, `test_empty_title_shows_an_error_and_saves_nothing` |
| US-01 | Copies must be a whole number ≥ 1 | `test_copies_must_be_a_whole_number_of_at_least_one`, `test_copies_that_are_not_valid_show_an_error` |
| US-01 | Available copies = total copies for a new book | `test_new_book_has_all_copies_available` |
| US-01 | The new book appears in the list | `test_new_book_appears_in_the_book_list` |
| US-02 | List shows title, author, total and available copies | `test_list_shows_title_author_and_copies` |
| US-02 | 0 available copies shows "Not available" | `test_book_with_no_available_copies_is_marked_not_available` |
| US-02 | Empty catalogue shows "No books yet" | `test_empty_catalogue_shows_no_books_yet` |
| US-03 | Title, author and total copies can be changed | `test_edit_book_saves_details_and_recalculates_available_copies` |
| US-03 | Total copies cannot go below the copies on loan | `test_update_book_rejects_invalid_changes[below-loaned-copies]` |
| US-04 | A book without active loans can be deleted | `test_book_without_loans_is_deleted`, `test_deleted_book_disappears_from_the_list` |
| US-04 | A book with an active loan cannot be deleted | `test_book_with_active_loan_cannot_be_deleted`, `test_delete_with_active_loan_shows_error` |

## Test and CI results

- 59 automated tests on `main`, all passing.
- CI (GitHub Actions) runs `pytest` on every pull request and every push to `main`. Every Sprint 1 PR was green before merging. Latest run: https://github.com/ibrahimErat/library-borrowing-system/actions

## Review feedback

Feedback received in pull request reviews:

- **#34 (Yiğidhan → Mert):** ran the full test suite locally and checked return date, stock count and double-return error. Approved.
- **#30 (İbrahim → Yiğidhan):** `update_book` changes total and available copies in one SQL statement, so stock can never become inconsistent. Suggested that `get_book` should raise `LibraryError` as in our contract (done in this sprint).
- **#33 (İbrahim → Mert):** validation is complete; warned about the file conflict with #30 (resolved before merging).
- **#35 (İbrahim → Abubakr):** tests written first and complete. Raised a question: deleting a book also deletes its returned loans, which removes them from the member's borrowing history (US-10).

No feedback from the instructor or other stakeholders was collected in Sprint 1.

## Backlog changes

- **US-10 (borrowing history):** new open question from the #35 review: should deleting a book keep its loan history? To be decided by the Product Owner before Sprint 3.
- **US-07 (return a book):** started early by Mert. Before merging, it must follow the shared rules: module `lending.py`, `today` passed in, and the copy given back through `catalog.put_back_copy` (DDD boundary).
- **Function contract:** `catalog.get_book` now raises `LibraryError` for an unknown book, as defined in work-plan Part 2.

## XP practice log

| XP practice | Evidence |
|---|---|
| **Test-first development** | Failing tests committed before the code: TS-05 in [#28](https://github.com/ibrahimErat/library-borrowing-system/pull/28/commits) (first commit "Add failing tests for the database foundation and base layout"); US-04 in [#35](https://github.com/ibrahimErat/library-borrowing-system/pull/35/commits) (first commit "Add failing tests for deleting a book"). |
| **Red → green → refactor** | [#PR](https://github.com/ibrahimErat/library-borrowing-system/pull/PR/commits): (1) failing test `test_get_book_raises_for_an_unknown_id`, (2) `get_book` raises `LibraryError` so the test passes, (3) refactor: the add and edit routes share one form-reading function. All tests green after each step. |
| **Continuous integration** | Every PR runs the full test suite on GitHub Actions; nothing was merged with a red build. |
| **Code review** | Every Sprint 1 feature PR (#30, #33, #35) was reviewed with a written comment before merging; #34 was reviewed by Yiğidhan. |
| **Collective code ownership** | Four PRs created the same files (`catalog.py`, `routes/books.py`). On 4 December İbrahim merged them one by one, combined the code, and connected the Add and Delete buttons to the list page. |

**Not done:** the planned pair-programming session did not take place in Sprint 1.

**What we learned:** working on the same new files in parallel caused conflicts in every PR. Creating the shared files first (as planned in the work plan) and merging small PRs quickly would have avoided this.

## Issue aging and work in progress

| Item | Created | PR opened | Merged | Days from issue to done |
|---|---|---|---|---|
| US-01 (#15) | 26 Nov | 3 Dec | 4 Dec | 8 |
| US-02 (#16) | 26 Nov | 25 Nov (#14) | 4 Dec (via #30 and #PR) | 8 |
| US-03 (#17) | 26 Nov | 30 Nov | 4 Dec | 8 |
| US-04 (#18) | 26 Nov | 4 Dec | 4 Dec | 8 |

Three of the four stories had no pull request until the sprint had already ended, and #30 waited four days for a review.

## Process problem (with dates)

- **Sprint end missed:** Sprint 1 was planned to end on 30 November. Only one story PR (#30) was open on that date; #33 and #35 were opened on 3–4 December, and everything was merged on 4 December.
- **Merging without review:** on 29 November, PR #29 was merged by its author without a review. It contained only the database foundation commits from #28 (also unreviewed), not the delete feature. The real US-04 work came later in #35.
- **Unresponsive member:** PR #14 had no update after 27 November; the remaining US-02 work was taken over on 4 December.

## Sprint 1 retrospective

*Collected by İbrahim from the Teams chat and the GitHub history on 4 December 2026, and shared with the team in the Teams group.*

- **Keep:** written code reviews that say what was checked (best example: Yiğidhan's review of #34).
- **Impediment:** PRs were opened at the end of the sprint, so reviews and conflicts piled up on the last day.
- **Improvement for Sprint 2:** every member opens a draft PR within **2 days** of starting a story, and every PR is reviewed within **48 hours**.
- **Owner:** Yiğidhan Soytürk (Sprint 2 Scrum Master).
- **How we check it:** at the Sprint 2 review, compare issue start dates with PR dates and PR open dates with review dates on GitHub.

## Sprint 2 goal (proposal)

A student can be registered as a member, borrow a book and return it, with the business rules BR01–BR06 enforced and tested.
