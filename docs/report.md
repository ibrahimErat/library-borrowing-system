# Library Borrowing System

## Project Report

**Course:** Software Development Methodologies 2026/2027  
**Project:** Library Borrowing System  
**Repository:** `ibrahimErat/library-borrowing-system`  
**Last updated:** 19 November 2026

## A. General Information

| Item | Description |
|---|---|
| Project title | Library Borrowing System |
| Course | Software Development Methodologies 2026/2027 |
| Team members | İbrahim Erat, Abubakr Gafarov, Mert Gumus, Dinkinesh Nure, Yiğidhan Soytürk |
| Programming language | Python |
| Backend | Flask |
| Database | SQLite |
| Version control | GitHub |
| Final version | To be completed in Sprint 3 |

## B. Problem and Scope

### Problem

Small libraries often manage books and borrowing records using paper or spreadsheets. Students cannot easily check book availability, and librarians may have difficulty tracking borrowed books and overdue returns.

### Product Goal

Our goal is to develop a simple web application that allows students to search for books, check availability, borrow and return books, and view their borrowing history.

Librarians will be able to manage books, register members, and monitor overdue loans.

### Target Users

**Students (Members)**

- Search for books.
- Check book availability.
- Borrow and return books.
- View borrowing history.

**Librarians**

- Add, edit, and delete books.
- Register members.
- Manage library records.
- View overdue loans.

### Intended Value

Students can easily find available books, while librarians can manage books and borrowing records in one system.

### User Journeys

1. Borrow a book.
2. Return a book.
3. Manage the library.

### Assumptions

- The system is designed for one library location.
- Librarians register students as members.
- Students select their member account when using the system.
- Sample data will be used for testing.

### Out of Scope

- Online payments and late fees.
- Email and SMS notifications.
- Mobile applications.
- Book reservations.
- Multiple library branches.
- External catalogue integration.

## C. Requirements

### Functional Requirements

The system includes the following main requirements:

| ID | Requirement |
|---|---|
| FR01 | Search books by title or author. |
| FR02 | Check book availability. |
| FR03 | Borrow books. |
| FR04 | Return books. |
| FR05 | View borrowing history. |
| FR06 | Manage books. |
| FR07 | Register members. |
| FR08 | Manage borrowing records. |
| FR09 | Monitor overdue loans. |

Detailed user stories and acceptance criteria are documented in `docs/backlog.md`.

### Business Rules

| ID | Business Rule |
|---|---|
| BR01 | A book cannot be borrowed when no copies are available. |
| BR02 | A member can borrow a maximum of three books at a time. |
| BR03 | The borrowing period is 14 days. |
| BR04 | A loan is overdue when its due date has passed and it has not been returned. |
| BR05 | Borrowing a book decreases its available copies by one. |
| BR06 | Returning increases its available copies by one. |

### Quality Requirements

| ID | Quality | Requirement |
|---|---|---|
| QS-01 | Data Integrity | Available copies must remain between zero and total copies. |
| QS-02 | Performance | Searching 1,000 books should take less than one second. |
| QS-03 | Usability | Borrowing should take no more than three clicks from the book list. |
| QS-04 | Maintainability | A new team member should be able to run the application using the README instructions in under ten minutes. |

### Requirement Changes

| Date | Change | Reason |
|---|---|---|
| 17 November 2026 | Login moved to a stretch goal. | Reduce development risk and focus on the main features. |
| 7 November 2026 | Book management divided into smaller user stories. | Make development and testing easier. |
| 7 November 2026 | Students handle borrowing and returning. | Give each user role clear responsibilities. |
| 15 December 2026 | US-10 (borrowing history): a Return button on active loans was added to the acceptance criteria. | The work plan asked for it and it was built in PR #45, so the backlog now matches the product. |
| 15 December 2026 | Product Owner decision: deleting a book also deletes its returned loans, so the history of a deleted book is not kept. | Raised in the review of PR #35. Keeping the history would change the delete code and the database close to the feature freeze (22 December). Accepted as a known limitation. |
| 27 December 2026 | US-11 (log in with a role) was not built. | It was a stretch goal and there was no capacity before the release. |

## D. Domain and Design

The system has three main domain entities:

**Book:** Stores book information, including title, author, total copies, and available copies.

**Member:** Stores registered student information, including name and email.

**Loan:** Records borrowing information, including borrow date, due date, and return date.

### System Architecture

The application uses a simple three-part architecture:

1. Frontend: HTML templates, CSS, and JavaScript.
2. Backend: Python Flask.
3. Database: SQLite.

Flask routes communicate with the domain logic, which handles business rules and database operations.

Automated tests are written using pytest, and GitHub Actions runs tests automatically.

Detailed architecture diagrams and technical decisions are documented in `docs/architecture.md`.

The project also uses the concepts of Catalog and Lending to separate book management from borrowing operations.

## E. Development Process

### Methodology: Scrum with XP Practices

Our team uses Scrum with selected Extreme Programming (XP) practices.

**Scrum**

Scrum helps our team organize work into short sprints, set goals, review progress, and improve collaboration.

**XP Practices**

We use:

- Test-first development.
- Pair programming.
- Code reviews.
- Small pull requests.
- Continuous Integration.

These practices help improve code quality and make teamwork easier.

### Development Timeline

| Sprint | Dates | Main Goal |
|---|---|---|
| Sprint 0 | 17–23 November 2026 | Setup and project planning |
| Sprint 1 | 24–30 November 2026 | Book management |
| Sprint 2 | 1–13 December 2026 | Members, borrowing, and returning |
| Sprint 3 | 14 December 2026–10 January 2027 | Search, overdue loans, history, and testing |
| Final | From 11 January 2027 | Final demonstration and individual defense |

### Sprint 0

Sprint 0 focuses on project setup, requirements, architecture, backlog preparation, team agreement, and GitHub collaboration.

The Sprint 0 review and retrospective will be documented in `docs/sprints/sprint-0.md`.

### Future Sprints

Sprint 1: Book management.

Sprint 2: Member registration, borrowing, and returning.

Sprint 3: Book searching, overdue tracking, borrowing history, testing, and final improvements.

## F. Implementation and Quality

### Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Flask | Backend framework |
| SQLite | Database |
| HTML | Website structure |
| CSS | Website styling |
| JavaScript | Basic website interactions |
| pytest | Automated testing |
| GitHub Actions | Continuous Integration |

### Development Approach

The team follows a modular development approach.

Book management is handled separately from borrowing operations to keep the system organized and easier to maintain.

### Testing Strategy

We will use automated unit tests to check business rules and route tests to check website functionality.

GitHub Actions will automatically execute tests when code is pushed or a pull request is created.

### CI/CD

The project uses GitHub Actions for Continuous Integration.

The workflow automatically installs dependencies and runs automated tests.

It has two jobs, which run on every pull request and on every push to `main`:

| Job | What it checks |
|---|---|
| `test` | Runs all automated tests and keeps a test report for each run. |
| `smoke` | Follows the README on a clean machine, starts the app and opens the main pages. |

The merge rule and the procedure for a broken `main` are in `docs/team-agreement.md`, section 11. Branch protection on `main` requires one approval and a passing `test` job. The `smoke` job became a required check too when this CI change was merged, because GitHub can only require a job after it exists on `main`.

#### Evidence: a failing CI run and its fix

On 16 December 2026 we broke a business rule on purpose in [PR #49](https://github.com/ibrahimErat/library-borrowing-system/pull/49) to check that CI stops a faulty change.

| Step | Change | Result |
|---|---|---|
| 1. Break | Loan period changed from 14 to 15 days, which violates BR03 ([8434ea4](https://github.com/ibrahimErat/library-borrowing-system/commit/8434ea47ed364eab13086d81d265b3865cc18fae)) | [CI failed](https://github.com/ibrahimErat/library-borrowing-system/actions/runs/49774026378): 2 of 148 tests failed and GitHub blocked the merge |
| 2. Fix | Loan period restored to 14 days ([939323e](https://github.com/ibrahimErat/library-borrowing-system/commit/939323e7257216193f389f12fea48687f00a6352)) | [CI passed](https://github.com/ibrahimErat/library-borrowing-system/actions/runs/49774134909): all 148 tests passed |

The failing tests were `test_due_date_is_14_days_after_borrowing` and `test_days_overdue_counts_days_after_the_due_date`. The `smoke` job stayed green, because the app still started. This shows why we need both: the smoke test finds an app that does not run, and the rule tests find an app that runs but gives wrong results.

Additional testing results and implementation evidence will be added during future sprints.

## G. Evaluation

This section will be completed in Sprint 3.

It will evaluate:

- Whether the project meets its requirements.
- Whether the main user journeys work correctly.
- Testing results.
- Scrum and XP practices.
- Project limitations.
- Possible future improvements.

## H. Individual Contributions

| Team Member | Sprint 0 Responsibilities |
|---|---|
| İbrahim Erat | Repository, website skeleton, automated tests, and CI. |
| Abubakr Gafarov | Product backlog and user story issues. |
| Mert Gumus | Team agreement and Definition of Done. |
| Dinkinesh Nure | Project definition, requirements draft, scope, and user journeys. |
| Yiğidhan Soytürk | Glossary, risks, and architecture documentation. |

Each member's contributions will be updated with GitHub issue, pull request, and review links throughout the semester.

### Mert Gumus: contributions and reviews

| Sprint | Work | Issue | Pull request |
|---|---|---|---|
| 0 | Team agreement and Definition of Done | [#4](https://github.com/ibrahimErat/library-borrowing-system/issues/4) | [#8](https://github.com/ibrahimErat/library-borrowing-system/pull/8) |
| 1 | US-01 Add a book (`add_book`, `/books/new`, tests) | [#15](https://github.com/ibrahimErat/library-borrowing-system/issues/15) | [#33](https://github.com/ibrahimErat/library-borrowing-system/pull/33) |
| 2 | US-07 Return a book (`lending.return_book`, `POST /loans/<id>/return`) | [#21](https://github.com/ibrahimErat/library-borrowing-system/issues/21) | [#34](https://github.com/ibrahimErat/library-borrowing-system/pull/34) |

Reviews written: [#26](https://github.com/ibrahimErat/library-borrowing-system/pull/26) (README usernames and board links).

### Abubakr Gafarov: contributions and reviews

Role: Product Owner in Sprint 1.

| Sprint | Work | Issue | Pull request |
|---|---|---|---|
| 0 | Product backlog with user stories and quality scenarios | [#3](https://github.com/ibrahimErat/library-borrowing-system/issues/3) | [#12](https://github.com/ibrahimErat/library-borrowing-system/pull/12) |
| 1 | US-04 Delete a book (`catalog.delete_book`, `POST /books/<id>/delete`, tests) | [#18](https://github.com/ibrahimErat/library-borrowing-system/issues/18) | [#35](https://github.com/ibrahimErat/library-borrowing-system/pull/35) |
| 2 | US-05 Register a member (`register_member`, `get_member`, `/members`, `/members/new`, tests) | [#19](https://github.com/ibrahimErat/library-borrowing-system/issues/19) | [#37](https://github.com/ibrahimErat/library-borrowing-system/pull/37) |
| 3 | US-09 See overdue loans (`lending.overdue_loans`, `/loans/overdue`, tests) | [#23](https://github.com/ibrahimErat/library-borrowing-system/issues/23) | [#44](https://github.com/ibrahimErat/library-borrowing-system/pull/44) |
| 3 | Exploratory testing: large numbers crash the app (bug) | [#55](https://github.com/ibrahimErat/library-borrowing-system/issues/55) | — |
| 3 | Bug fix: Delete asks for confirmation first (`GET /books/<id>/delete` page, `catalog.check_can_delete`, tests) | [#53](https://github.com/ibrahimErat/library-borrowing-system/issues/53) | [#57](https://github.com/ibrahimErat/library-borrowing-system/pull/57) |

Reviews written: [#38](https://github.com/ibrahimErat/library-borrowing-system/pull/38) (copy availability), [#45](https://github.com/ibrahimErat/library-borrowing-system/pull/45) (borrowing history), [#58](https://github.com/ibrahimErat/library-borrowing-system/pull/58) (US-10 Product Owner decision), [#59](https://github.com/ibrahimErat/library-borrowing-system/pull/59) (return to the history page).

## I. References and Reproduction

### Project Resources

- GitHub repository: https://github.com/ibrahimErat/library-borrowing-system
- Project board: https://github.com/users/ibrahimErat/projects/1
- Setup instructions: `README.md`
- Product backlog: `docs/backlog.md`
- Architecture: `docs/architecture.md`
- Team agreement: `docs/team-agreement.md`
- Glossary: `docs/glossary.md`
- Risk list: `docs/risks.md`

### References

- Agile Manifesto.
- The Scrum Guide.
- Atlassian Agile Coach.

### Reproduction

The application can be installed and executed using the setup instructions in the project README.

Testing instructions and database initialization steps will also be documented there.

---

**Document Status:** Sprint 0 Draft  
**Prepared by:** Dinkinesh Nure  
**Reviewer:** Yiğidhan Soytürk
