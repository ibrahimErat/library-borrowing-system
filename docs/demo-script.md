# Demo Script and Release Check

Used for the Sprint 3 review and the final demo (Lab 15). The journeys J1–J3 are defined in [backlog.md](backlog.md).

**Length:** about 8 minutes. **Presenter's computer:** one member shares the screen; a second member has the app running as a backup.

## 1. Before the demo

Do this at least 15 minutes before the start. For the release check, use the tag that is being tested (for example `v1.0-rc1`); for the final demo, use `v1.0`.

**macOS and Linux (Terminal):**

```bash
git clone https://github.com/ibrahimErat/library-borrowing-system.git
cd library-borrowing-system
git checkout v1.0-rc1            # the version being tested; skip this to use the latest main
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
flask --app app init-db          # deletes existing data
flask --app app seed --demo      # sample data plus one overdue loan
pytest -q                        # all tests must pass
flask --app app run
```

**Windows (PowerShell):**

```powershell
git clone https://github.com/ibrahimErat/library-borrowing-system.git
cd library-borrowing-system
git checkout v1.0-rc1            # the version being tested; skip this to use the latest main
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
flask --app app init-db          # deletes existing data
flask --app app seed --demo      # sample data plus one overdue loan
pytest -q                        # all tests must pass
flask --app app run
```

If PowerShell refuses to run `Activate.ps1`, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` first. This only affects the open window.

`git checkout v1.0-rc1` shows a "detached HEAD" message. That is expected: you are looking at the tagged version, not a branch.

Open http://127.0.0.1:5000.

The sample data has 10 books, 3 members and one loan: John Smith has *Crime and Punishment*, which is 5 days overdue. All names are invented.

## 2. J1: Borrow a book (student)

| Step | Action | Expected result | Shows |
|---|---|---|---|
| 1 | On **Books**, search for `tolkien` | Only *The Hobbit* is listed, 2 copies available | US-02, US-08 |
| 2 | Next to the book, choose **Jane Doe** and click **Borrow** | "Jane Doe borrowed 'The Hobbit'. Due date: ..." with a date 14 days from today; 1 copy left | US-06, BR03, BR05 |
| 3 | Search for `crime` | *Crime and Punishment* is "Not available" and has no Borrow button | BR01 |
| 4 | Borrow *1984* and *Brave New World* for Jane Doe, then try *Clean Code* | "A member can have at most three active loans." | BR02 |

## 3. J2: Return a book (student)

| Step | Action | Expected result | Shows |
|---|---|---|---|
| 1 | Open **Members**, then **History** next to Jane Doe | Three active loans, each marked "Not returned" | US-10 |
| 2 | Click **Return** next to *The Hobbit* | "Book returned." and 2 copies are available again | US-07, BR06 |
| 3 | Open Jane Doe's **History** again | *The Hobbit* has today's return date, is below the active loans and has no Return button | US-10 |

## 4. J3: Manage the library (librarian)

| Step | Action | Expected result | Shows |
|---|---|---|---|
| 1 | **Books → Add a book**: *Refactoring*, Martin Fowler, 1 copy | "Book added." | US-01 |
| 2 | Click **Edit** next to it and change the copies to 2 | "Book updated." | US-03 |
| 3 | Click **Delete** next to *Crime and Punishment* | It is refused, because the book has an active loan | US-04 |
| 4 | **Members → Register a member**: Maria Nowak, `maria.nowak@example.com`; then register the same email again | "Member registered.", then "A member with this email already exists." | US-05 |
| 5 | Open **Overdue** | John Smith, his email, *Crime and Punishment*, the due date and 5 days overdue | US-09, BR04 |

## 5. If something goes wrong

| Problem | What to do |
|---|---|
| The data is wrong or a step was done twice | Stop the app, run `flask --app app init-db` and `flask --app app seed --demo`, start it again (about 10 seconds) |
| "Address already in use" (on a Mac, AirPlay often uses port 5000) | `flask --app app run --port 5001` and open http://127.0.0.1:5001 |
| The app does not start | Check the version with `git describe --tags`, activate `.venv` again, run `pip install -r requirements.txt` again |
| A page shows an error | Say what was expected, show the test that covers this step, continue with the next journey, and log a bug issue afterwards |
| The presenter's computer or connection fails | The second member shares the screen and continues from the same step |

## 6. Smoke test on other computers

Follow section 1 exactly as written, then do J1 steps 1–2, J2 steps 1–2 and J3 step 5. QS-04 asks for less than ten minutes from clone to a running app. Add a row with the real result, also if it failed.

| Date | Member | System | Version | Clone to running app | Result |
|---|---|---|---|---|---|
| 16 December 2026 | İbrahim Erat | macOS, new clone and new virtual environment | Development version: `main` together with #46, #49 and the PR that adds this file | Under 1 minute | Passed: all steps of J1–J3, 158 tests |
| 16 December 2026 | Yiğidhan Soytürk | Windows | Development version: #50 together with #46 (search) | Not measured | Passed: 158 tests; search, borrowing, history, return and the overdue page checked ([review on #50](https://github.com/ibrahimErat/library-borrowing-system/pull/50)) |
| — | Another member | — | `v1.0-rc1` (with `git checkout v1.0-rc1`) | — | Not done yet |

GitHub Actions repeats the setup on a clean Linux machine for every pull request (the `smoke` job). It does not replace the test on another member's computer.

## 7. Release steps

1. All Sprint 3 features are merged, CI on `main` is green and no open bug blocks a journey.
2. Tag the release candidate: `git tag -a v1.0-rc1 -m "Release candidate 1"` and `git push origin v1.0-rc1`.
3. Another member does the smoke test in section 6 with this tag: clone, then `git checkout v1.0-rc1`, then follow section 1 for their system.
4. Fix the problems found, each with its own pull request. If anything changed, tag `v1.0-rc2` and repeat step 3.
5. Tag the final version as `v1.0`.
