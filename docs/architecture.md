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
- **Consequences:** New databases enforce the bounds for inserts and updates. Existing database files require a schema migration to gain the constraint. Disposable demo databases can be rebuilt with `flask --app app init-db` and reseeded, which deletes their data. The copy helpers do not commit. Callers must wrap the stock change and loan write in the same `with db:` block. Tests force a later write to fail and check that both changes roll back. Verify the complete lending flows again after integration.

## Sprint 2: Catalog and Lending Context

The catalog module manages book information and copy availability. Flask routes communicate with the catalog functions, which interact with the SQLite database.

```mermaid
flowchart LR
    U["Student / Librarian"] --> R["Flask book routes<br/>app/routes/books.py"]
    R --> C["Catalog logic<br/>app/catalog.py"]
    C --> DB[("SQLite<br/>Book · Loan")]
    T["pytest tests"] -.-> C
```

### Copy Management

- `take_copy()` decreases the available copies when a book is borrowed.
- `put_back_copy()` increases the available copies when a book is returned.
- The system prevents borrowing when no copies are available.
- The system prevents returning more copies than the total number of copies.
- Missing books raise a LibraryError.

### Catalog decision: copy availability (see ADR-002)

- **Context:** The system must maintain correct book availability during borrowing and returning.
- **Decision:** Keep copy management rules in the catalog domain logic and use conditional SQL updates.
- **Consequences:** Prevents invalid copy counts, keeps business rules separate from routes, and allows automated testing.

### Context map: Catalog, Members and Lending

Added at the end of Sprint 2 to complete the sketch above with the Lending side.

```mermaid
flowchart LR
    subgraph Catalog["Catalog context (app/catalog.py)"]
        B[("book")]
    end
    subgraph Members["Members context (app/members.py)"]
        M[("member")]
    end
    subgraph Lending["Lending context (app/lending.py)"]
        L[("loan")]
    end
    Lending -- "take_copy(book_id) / put_back_copy(book_id)" --> Catalog
    Lending -- "get_member(member_id)" --> Members
    Lending -- "get_book(book_id)" --> Catalog
```

| Context | Owns | Offers to others | Uses |
|---|---|---|---|
| Catalog | `book` table: title, author, total and available copies | `get_book`, `take_copy`, `put_back_copy` | — |
| Members | `member` table: name, unique email | `get_member` | — |
| Lending | `loan` table: borrow, due and return dates | `borrow_book`, `return_book`, `active_loan_count` | Catalog and Members, by id only |

- **What crosses the boundary:** only ids (`book_id`, `member_id`) and `LibraryError`. Lending never reads or writes book columns directly; it asks Catalog to take or put back a copy.
- **Rules per context:** BR01 and BR05/BR06 (copy bounds) live in Catalog. BR02 (three active loans) and BR03 (14-day period) live in Lending.
- **When borrowing fails:** if any rule fails, Lending raises `LibraryError` before or inside one `with db:` block, so no loan is created and the copy count is unchanged (ADR-002).
- **Relationship:** Lending is downstream of Catalog and Members (customer/supplier). One shared SQLite database is kept on purpose; the boundary is enforced in code, not by separate databases.
