# Architecture

## Sprint 0 sketch

A simple three-part web application. The diagrams render automatically on GitHub.

```mermaid
flowchart LR
    U["Student / Librarian<br/>(web browser)"] -->|HTTP requests,<br/>HTML forms| F
    subgraph F["Flask application (Python)"]
        R["Routes<br/>(pages and forms)"] --> S["Domain logic<br/>(books, members, loans,<br/>business rules BR01–BR06)"]
        S --> D["Data access"]
    end
    D -->|SQL| DB[("SQLite database<br/>Book · Member · Loan")]
    T["pytest + GitHub Actions CI"] -.->|tests every pull request| F
```

- **Frontend:** HTML pages rendered by Flask templates, with CSS and a little JavaScript.
- **Backend:** Flask routes call the domain logic. Business rules live in the domain logic, not in the routes, so they can be unit-tested without a browser.
- **Database:** SQLite file. Each table has a unique ID.
- **Quality:** pytest for unit and route tests; GitHub Actions runs them on every pull request.

No REST API, microservices or extra patterns are planned: the product is a single small web app and does not need them.

## Use-case view

```mermaid
flowchart LR
    Student((Student))
    Librarian((Librarian))
    Student --- UC1[Search books]
    Student --- UC2[Check availability]
    Student --- UC3[Borrow a book]
    Student --- UC4[Return a book]
    Student --- UC5[View borrowing history]
    Librarian --- UC6[Manage books]
    Librarian --- UC7[Register members]
    Librarian --- UC8[View overdue loans]
```

## Initial domain model

```mermaid
classDiagram
    class Book {
        id
        title
        author
        total_copies
        available_copies
    }
    class Member {
        id
        name
        email
    }
    class Loan {
        id
        borrow_date
        due_date
        return_date
        is_active()
        is_overdue(today)
    }
    Member "1" --> "0..*" Loan : has
    Book "1" --> "0..*" Loan : is borrowed in
```

## Architecture decision records

### ADR-001: Flask + SQLite monolith (Sprint 0)

- **Context:** small team, short timeline, some members are new to web development.
- **Options:** (a) Flask + SQLite single app; (b) separate frontend framework (React) + REST API backend.
- **Decision:** (a) Flask + SQLite.
- **Consequences:** + one language (Python), fast setup, no server needed for the database, easy to test with pytest. − Less suitable for many simultaneous users; acceptable for the semester scope.

### ADR-002: Preserve available copy counts (Sprint 2)

**QS-01 (data integrity)**

| Trigger | Environment | Response | Measure |
|---|---|---|---|
| A member borrows the last copy, tries to borrow when no copies remain, or tries to return a loan twice. | The Flask app uses SQLite with an initialized catalogue. | A valid loan operation updates the loan and stock together. An invalid operation leaves both unchanged. | Zero committed books have available copies below zero or above total copies. A rejected operation changes zero loan or book rows. |

- **Option A:** Validate in Python only. This gives clear application errors, but another write path can bypass the checks.
- **Option B:** Keep application validation, add a SQLite constraint, and use one transaction per loan operation. The database enforces stock bounds even when application validation is bypassed.
- **Decision:** Choose option B. SQLite enforces `CHECK (available_copies BETWEEN 0 AND total_copies)`. Lending owns the transaction for each borrow or return, and Catalog must leave the stock write in that transaction so a later failure can roll back both changes.
- **Consequences:** New databases enforce the bounds for inserts and updates. Existing database files require a schema migration to gain the constraint. Disposable demo databases can be rebuilt with `flask --app app init-db` and reseeded, which deletes their data. Loan transaction behavior still needs to be verified against the integrated borrow and return changes.
