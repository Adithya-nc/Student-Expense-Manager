# Expense manager code review

Scope includes the active Flask routes, database adapter, expense validation, dashboard scripts, test discovery and local startup. The archived copy in `legacy/` is excluded.

## Fixed defects

| Impact | Finding | Change and verification |
| --- | --- | --- |
| High | POST returned the first sorted expense, which could be pinned or newer than the insert. | Read the inserted ID from the database. The regression test creates a backdated expense under a pin. |
| High | Live search hid rows visually while CSV still downloaded them. Payment details disappeared on export and import. | CSV selects visible rows. Both downloads include payment method. Checked a filtered download in Chromium and added a CSV import test. |
| Medium | Extra CSV cells and non-string JSON fields could raise exceptions. SQLite accepted amounts outside the PostgreSQL column range. | Skip rows with extra cells, validate types and enforce the same maximum on both backends. |
| Medium | Goal and recurring names were interpreted as markup. | Escape user-entered text before building local cards. |
| Medium | Hidden sections prevented quick entry. UTC conversion could shift preset dates. | Reveal the form before focusing it and use calendar components for date presets. |
| Medium | Root test collection loaded a stale package. Root Compose referenced a missing Dockerfile. | Archive the flat copy, select the active suite in pytest.ini and build from the active folder. |
| Medium | Development startup exposed the debugger on all interfaces. Health errors exposed exception details. | Bind to loopback, disable debug by default and log errors server-side. |

## Remaining risks

- **High before shared deployment.** The app has no sign-in, per-user ownership or CSRF protection. Anyone with access can read, modify or clear the shared ledger. Restrict access until these controls and unique deployment secrets are in place.
- **Medium for imports.** CSV uploads are read into memory and valid rows commit individually. Large files may exhaust resources and interrupted imports can leave partial data. Add a size limit and transactional import before bulk use.
- **Medium for spreadsheet users.** CSV quoting does not prevent spreadsheet formula evaluation. Import untrusted titles and notes as plain text.
- **Accounting precision.** SQLite REAL and Python floats can round fractional amounts differently from decimal accounting systems. Consider storing integer paise for reconciliation.

## Manual regression check

Create two expenses with different titles and payment methods. Search for one without submitting the form, export CSV, and check the row count and payment method. Select Last month and check both dates. From Expenses, select Add expense and check that the title field receives focus. Repeat at a narrow phone width.
