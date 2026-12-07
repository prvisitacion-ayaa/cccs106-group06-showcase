# Learn2Earn

Academic note-sharing and reward platform for CSPC students (CCCS 106 final project).
Students upload notes, an administrator reviews them, approved notes earn **Learn Points**,
and points unlock premium features. Search uses **TF-IDF with cosine similarity**.

> Demo video: _add link here_ &nbsp;|&nbsp; Screenshots: _add to `docs/screenshots/` (light, dark, phone width)_

## Features

- Register / login (PBKDF2-salted password hashes) and a first-run administrator setup (no default password). Students must use `username@my.cspc.edu.ph`.
- **Forgot password with a one-time code**: a 6-digit code is emailed (valid 10 minutes, 5 attempts, 60 s resend wait, single use, stored only as a hash).
- **Browse Notes**: ranked search (TF-IDF + cosine similarity) with relevance labels.
- **Upload / edit notes**: drafts, validation, and file attachments (PDF, DOCX, PPTX, PNG, JPG, TXT, MD up to 100 MB; text is extracted from PDF, DOCX, PPTX, TXT and MD so the notes are searchable; type, signature and size are checked, files are copied into the app's data folder).
- **Moderation workflow**: Draft → Pending → Approved / Rejected → Archived, with reviewer comments.
- **Learn Points**: awarded on approval (10, +5 for a strong accuracy score), never twice per note.
- **Premium features** (redeemed once with points, see below).
- **Note Accuracy Evaluation**: scores notes on relevance, clarity, completeness and consistency with trusted references, and ranks several notes of one subject.
- Dashboards for students and administrators, activity feed, user and reference management.
- Light/dark theme (remembered), responsive layout (navigation rail on desktop, bottom bar on phones), **Undo** for deletes and status changes.

## Run it

Requires Python 3.12+.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
flet run src/main.py
```

First launch: click **First-time setup** on the login screen to create the administrator, then use
**Load synthetic demo data** on the admin dashboard if you want sample notes.

## Email setup for the password reset code

The app sends the code through your SMTP server. Set these environment variables before launching
(never put real credentials in the code or in git):

```bash
export SMTP_HOST=smtp.example.com
export SMTP_PORT=587
export SMTP_USER=your-sender-account
export SMTP_PASSWORD=your-app-password
export SMTP_FROM=learn2earn@example.com
```

Without `SMTP_HOST` the Forgot password screen tells the user that email is not set up. Reset is
available to student accounts only (`@my.cspc.edu.ph`).

## Learn Points and premium features

Points are earned only when an administrator approves a note: **10 points**, **+5** if its accuracy
score is 70 or higher, never twice for the same note. Points are spent inside the platform only.

| Feature | Cost | What it does |
|---|---|---|
| Enhanced Resource Filters | 50 | Adds subject and year-level filters to Browse Notes |
| Expanded Saved Resources | 75 | Raises the saved-notes limit from 5 to 20 |
| Priority Review Queue | 100 | Your pending notes appear first in the administrator's queue |

Each feature is unlocked once and stays unlocked.

## Tests and lint

```bash
pytest --cov --cov-report=term-missing
ruff check .
```

Tests cover the repository, backend services and every ViewModel (78 tests with 92% total code coverage); none open a window. Ruff lint checks pass without an issue.
CI (`.github/workflows/ci.yml`) runs ruff and pytest on every push.

## Architecture (MVVM)

```
src/
  main.py            entry point, logging, screen switching
  views/             Flet screens only; no SQL, no business rules
  viewmodels/        rules, validation, workflow, points, undo (no Flet imports)
  services/          recommender (TF-IDF), accuracy evaluator, password hashing
  data/              SQLite schema, Repository (the only SQL), models, demo seed, paths
```

Data flow: View → ViewModel → Repository → SQLite. Views never touch the database.

### State management (State Option)

| Requirement | Where |
|---|---|
| Shared state observed by views | `viewmodels/store.py` (`AppStore`: current user, subscribers, undo stack) |
| Workflow with 5 states | `viewmodels/workflow.py` (`NoteStatus`, allowed transitions, role checks) |
| Undo | `AppStore.push_undo` / `undo`; delete is a soft-delete, status changes reverse points |
| Persisted preferences | `settings` table: theme (per device), My Notes sort (per user) |
| Derived state | balances, counts and summaries are computed from the database, never stored twice |

### Database

Learn2Earn uses SQLite as its datbase management system for storing and managing application data. The database file, `learn2earn.db`, is stored in the application's per-user data directory. The application uses the `FLET_APP_STORAGE_DATA` environment variable when available; otherwise, it uses the operating system's default user data folder.

The database consists of nine tables:

- `users` – stores the student and administrators information.
- `notes` – stores uploaded notes with its details, such as ownership, status, and evaluation information.
- `saved_notes` – connect the users with the notes they saved.
- `points_ledger` – records the LearnPoints earned or deducted through application transactions.
- `redemptions` – stores users redemption record
- `reference_materials` – stores references used for note evaluation.
- `activity_log` – records the activities of the user.
- `password_resets` – stores password reset verification information.
- `settings` – stores application and user preference settings.

Foreign key constraints are enabled to maintain relationships between related records. Database queries use parameterized SQL statements to reduce the risk of SQL injection.

### Data and Privacy

Passwords are stored as salted PBKDF2 password hashes instead of plaintext passwords. Password reset codes are also stored as hashes.

Uploaded files are stored in the application's data directory, while their corresponding file paths and details are recorded in the database.

Learn Points are used only within the platform and have no cash value. The application stores its database and uploaded files separately from the source-code directory to support persistent local storage.

## Build a desktop app

```bash
flet build windows     # or: macos, linux
```

Not yet verified here: building with scikit-learn bundled. Try the build early and check that search still works in the packaged app.

## Known limitations

- Accuracy scores measure text similarity and writing structure; they do not prove correctness (stated in the app).
- Text is read from attached PDF, DOCX, PPTX, TXT and MD files and placed in the note text for review. Scanned PDFs and images have no text layer (no OCR), so for those paste the key text into the note.
- Password reset needs an SMTP server; there is no email verification at registration, and administrators cannot reset by email.
- Learn Points have no cash value and exist only inside the platform.
- The UI was written for Flet 0.86.5 but not executed on a real display during development (see AI disclosure).

## Team

Visitacion, Princess Shayla B. · Villazer, Devine Grace S. · Nomo, Micabelle Allison L.

## AI use disclosure

An AI assistant (Claude, by Anthropic) was used to restructure the original UI prototype into this
MVVM project, write the SQLite repository, services, ViewModels, tests and this documentation.
In its environment the Flet UI could not be launched, so the views were only checked with a stubbed
Flet module; the repository, services and ViewModels are covered by the pytest suite.
**Team members must review, run and be able to explain all code, and edit this section to
accurately describe their own contribution and verification.**

## License

MIT, see [LICENSE](LICENSE). Only synthetic demo data is included.
