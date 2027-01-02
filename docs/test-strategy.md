# Sprint 3 Test Strategy

## 1. Testing Goal

The goal is to check that the Library Borrowing System works correctly, follows business rules, and is easy to use.

We use automated tests with pytest, GitHub Actions CI, and manual exploratory testing.

## 2. Risks and Test Coverage

| Risk | Severity | Test coverage |
|---|---|---|
| QS-01: Book stock becomes negative | High | Borrowing tests in `tests/test_borrow_book.py` |
| BR02: A member borrows more than 3 books | High | `tests/test_borrow_book.py` |
| BR03: Incorrect 14-day due date | High | Borrowing tests |
| BR04: A loan due today is marked overdue | High | `tests/test_overdue_loans.py` |
| QS-02: Searching 1,000 books takes over 1 second | Medium | `test_search_1000_books_finishes_in_under_one_second` |
| QS-04: Application fails on a new computer | High | GitHub Actions `smoke` job and manual installation |

These are the planned test areas. Exact automated test names will be verified against the repository.

## 3. User Journeys J1–J3

We will check the main user journeys using automated tests and manual testing.

| Journey | Automated coverage | Manual testing |
|---|---|---|
| J1: Book management | Book creation, editing and deletion tests | Add, edit and delete books |
| J2: Borrowing and returning | Borrowing, returning and business-rule tests | Borrow a book, return it and check stock |
| J3: Search and loan history | Search and history tests | Search for books and view borrowing history |

Manual testing will follow `docs/demo-script.md`.

## 4. Exploratory Testing

The following cases will be tested manually:

1. Submit forms with empty fields.
2. Enter very long book titles.
3. Try entering negative book copies.
4. Register the same email using different letter cases.
5. Try returning the same loan twice.
6. Complete journeys J1–J3.

Results will be recorded after testing with Abubakr.

### Existing Bug Issues

The following usability problems have already been reported:

- [#52](https://github.com/ibrahimErat/library-borrowing-system/issues/52): Borrowing from search results clears the search.
- [#53](https://github.com/ibrahimErat/library-borrowing-system/issues/53): Deleting a book does not ask for confirmation.
- [#54](https://github.com/ibrahimErat/library-borrowing-system/issues/54): Returning from history goes back to the book list.

These issues were reported by Ibrahim. Additional problems discovered during exploratory testing will be logged as GitHub issues with the `bug` label.

## 5. Continuous Integration

GitHub Actions runs automated tests to detect problems.

The team previously reported 148 passing tests on main. More changes have been merged since then.

The latest test count and successful CI run on main still need to be verified before final validation.

## 6. Open Risks

Some areas still need further testing:

- Two members borrowing the last available copy at the same time.
- Differences between browsers.
- Installation on different computers.
- Unexpected user inputs not covered by automated tests.

## 7. Final Validation

Before release, we will:

1. Check the latest automated test results.
2. Complete exploratory testing.
3. Record discovered bugs.
4. Verify the release candidate using the demo script.
5. Update the final testing report.
